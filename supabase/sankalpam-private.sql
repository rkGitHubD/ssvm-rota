-- SSVM Rota — Sankalpam details kept to who needs them. Run AFTER save-permissions.sql.
-- Paste this whole file into Supabase → SQL Editor → New query → Run. Safe to re-run.
--
-- Admins load everything.
-- Rota Leads: only this week's sponsors (rota days from today to 7 days ahead) come
--   with gothram, nakshatram and family — for the dashboard card and the Sankalpam
--   message. The rest of the donor list, sponsorships and other people's bookings
--   come as names only. No donor or sponsor phone numbers or emails.
--   Rota Sheets are unchanged (they fill them in on the day).
-- Everyone else (Secondary, volunteers): no gothram, nakshatram or family anywhere
--   (donors, sponsorships, Rota Sheets, other people's bookings) and no donor contacts.
--   Their own bookings keep their details, so the booking form can refill them.
-- When a Rota Lead or member saves the bookings list, the stored details on everyone
-- else's bookings are kept, so nothing is lost.

begin;

-- Remove these keys anywhere inside a JSON value
create or replace function public._rota_drop(p jsonb, k text[])
returns jsonb language plpgsql immutable as $$
declare r jsonb;
begin
  case jsonb_typeof(p)
    when 'object' then
      select coalesce(jsonb_object_agg(key, _rota_drop(value, k)), '{}'::jsonb) into r from jsonb_each(p) where not (key = any(k));
    when 'array' then
      select coalesce(jsonb_agg(_rota_drop(value, k) order by i), '[]'::jsonb) into r from jsonb_array_elements(p) with ordinality as t(value, i);
    else r := p;
  end case;
  return r;
end $$;

-- Any of these dates ("YYYY-MM-DD") from today to 7 days ahead
create or replace function public._rota_this_week(p_dates jsonb)
returns boolean language sql stable as $$
  select exists (select 1 from jsonb_array_elements_text(case when jsonb_typeof(p_dates) = 'array' then p_dates else '[]'::jsonb end) d
                 where d ~ '^\d{4}-\d{2}-\d{2}$' and d::date between current_date and current_date + 7);
$$;

-- What a Rota Lead (p_lead) or another member is sent for one data set
create or replace function public._rota_for_member(p_key text, p_value jsonb, p_member text, p_lead boolean default false)
returns jsonb language plpgsql stable as $$
declare
  sk   text[] := array['gothram', 'nakshatram', 'family', 'orderGothram', 'orderNakshatram'];
  week text[];
begin
  if p_key = 'rota-sponsorships' and jsonb_typeof(p_value) = 'array' then
    return (select coalesce(jsonb_agg(
      case when jsonb_typeof(a->'donations') = 'array' then a || jsonb_build_object('donations', (
        select coalesce(jsonb_agg(case when p_lead and _rota_this_week(d->'rotaDates') then d - 'contact' - 'email'
                                       else _rota_drop(d, sk || array['contact', 'email']) end order by j), '[]'::jsonb)
        from jsonb_array_elements(a->'donations') with ordinality as u(d, j)))
      else a end order by i), '[]'::jsonb)
      from jsonb_array_elements(p_value) with ordinality as t(a, i));
  elsif p_key = 'rota-donors' and jsonb_typeof(p_value) = 'array' then
    if p_lead then
      select coalesce(array_agg(distinct lower(trim(d->>'donor'))), '{}') into week
      from app_data, jsonb_array_elements(value) a, jsonb_array_elements(coalesce(a->'donations', '[]'::jsonb)) d
      where key = 'rota-sponsorships' and _rota_this_week(d->'rotaDates');
    end if;
    return (select coalesce(jsonb_agg(case when p_lead and lower(trim(x->>'name')) = any(coalesce(week, '{}')) then x - 'contact' - 'email'
                                           else _rota_drop(x, sk || array['contact', 'email']) end order by i), '[]'::jsonb)
            from jsonb_array_elements(p_value) with ordinality as t(x, i));
  elsif p_key = 'rota-sheets' then
    return case when p_lead then p_value else _rota_drop(p_value, sk) end;
  elsif p_key = 'rota-offers' and jsonb_typeof(p_value) = 'array' then
    return (select coalesce(jsonb_agg(case when x->>'memberId' is distinct from p_member
                                            and not (p_lead and _rota_this_week(jsonb_build_array(x->'date')))
                                           then x - 'gothram' - 'nakshatram' - 'family' else x end order by i), '[]'::jsonb)
            from jsonb_array_elements(p_value) with ordinality as t(x, i));
  end if;
  return p_value;
end $$;

create or replace function public.rota_load(p_token uuid)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare
  s      public.rota_sessions := _rota_session(p_token);
  v_lead boolean;
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  v_lead := exists (select 1 from app_data, jsonb_array_elements(value) m
                    where key = 'rota-members' and m->>'id' = s.member_id and m->>'role' = 'primary');
  return jsonb_build_object('data', (
    select coalesce(jsonb_object_agg(key, case when s.is_admin then _rota_strip(key, value)
                                               else _rota_for_member(key, _rota_strip(key, value), s.member_id, v_lead) end), '{}'::jsonb)
    from app_data where key like 'rota-%' and key <> 'rota-supabase-cfg'));
end $$;

create or replace function public.rota_save(p_token uuid, p_key text, p_value jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s        public.rota_sessions := _rota_session(p_token);
  v_role   text;
  v_old    jsonb;
  v_m      jsonb;
  v_manage boolean;
  v_admins text[];
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if p_key !~ '^rota-[a-z]+$' or p_key = 'rota-supabase-cfg' then
    return jsonb_build_object('error', 'Unknown data set');
  end if;

  if not s.is_admin then
    select m->>'role' into v_role from app_data, jsonb_array_elements(value) m
    where key = 'rota-members' and m->>'id' = s.member_id;
  end if;
  v_manage := s.is_admin or v_role = 'primary';

  if not s.is_admin and not (
       p_key in ('rota-rotas', 'rota-offers', 'rota-members')
    or (v_manage and p_key in ('rota-sheets', 'rota-registers', 'rota-regentries', 'rota-cash'))) then
    return jsonb_build_object('error', case when p_key = 'rota-config' then 'Only the admin can change settings'
                                            else 'You don''t have permission to change this' end);
  end if;

  if p_key = 'rota-config' then
    if not s.is_admin then return jsonb_build_object('error', 'Only the admin can change settings'); end if;
  elsif p_key = 'rota-members' then
    if jsonb_typeof(p_value) <> 'array' then return jsonb_build_object('error', 'Bad member list'); end if;
    select value into v_old from app_data where key = 'rota-members' for update;
    v_old := coalesce(v_old, '[]'::jsonb);
    select coalesce(array_agg(o->>'id'), '{}') into v_admins
    from jsonb_array_elements(v_old) o where o->'isAdmin' = 'true'::jsonb;

    if v_manage and not s.is_admin and exists (
      select 1 from unnest(v_admins) a
      where not exists (select 1 from jsonb_array_elements(p_value) x where x->>'id' = a)) then
      return jsonb_build_object('error', 'Only an admin can remove an admin');
    end if;

    for v_m in select * from jsonb_array_elements(p_value) loop
      if length(trim(coalesce(v_m->>'pin', ''))) >= 4
         and (s.is_admin or v_m->>'id' = s.member_id
              or (v_manage and not (v_m->>'id' = any(v_admins)))) then
        perform _rota_set_pin(v_m->>'id', v_m->>'pin');
      end if;
    end loop;

    if not v_manage then
      -- keep stored list; take only the caller's own record, minus role/approval/admin changes
      p_value := (
        select coalesce(jsonb_agg(
          case when o->>'id' = s.member_id and n.m is not null
               then (n.m - 'role' - 'approved' - 'isAdmin')
                    || jsonb_build_object('id', o->>'id')
                    || jsonb_strip_nulls(jsonb_build_object('role', o->'role', 'approved', o->'approved', 'isAdmin', o->'isAdmin'))
               else o end order by i), '[]'::jsonb)
        from jsonb_array_elements(v_old) with ordinality as t(o, i)
        left join lateral (select x as m from jsonb_array_elements(p_value) x where x->>'id' = o->>'id' limit 1) n on true);
    elsif not s.is_admin then
      -- Rota Lead: any edits, but admin flags stay as stored
      p_value := (
        select coalesce(jsonb_agg(
          (x - 'isAdmin') || case when x->>'id' = any(v_admins)
                                  then jsonb_build_object('isAdmin', true) else '{}'::jsonb end
          order by i), '[]'::jsonb)
        from jsonb_array_elements(p_value) with ordinality as t(x, i));
    end if;
  end if;

  -- Rota Leads and members were sent the bookings without others' Sankalpam details: keep the
  -- stored details on everyone else's bookings when they save the list.
  if p_key = 'rota-offers' and not s.is_admin and jsonb_typeof(p_value) = 'array' then
    select value into v_old from app_data where key = 'rota-offers' for update;
    p_value := (
      select coalesce(jsonb_agg(
        case when x->>'memberId' is distinct from s.member_id and o.o is not null
             then (x - 'gothram' - 'nakshatram' - 'family')
                  || jsonb_strip_nulls(jsonb_build_object('gothram', o.o->'gothram', 'nakshatram', o.o->'nakshatram', 'family', o.o->'family'))
             else x end order by i), '[]'::jsonb)
      from jsonb_array_elements(p_value) with ordinality as t(x, i)
      left join lateral (select y as o from jsonb_array_elements(coalesce(v_old, '[]'::jsonb)) y
                         where y->>'id' = x->>'id' limit 1) o on true);
  end if;

  insert into app_data (key, value) values (p_key, _rota_strip(p_key, p_value))
  on conflict (key) do update set value = excluded.value;
  return jsonb_build_object('ok', true);
end $$;

drop function if exists public._rota_for_member(text, jsonb, text);
revoke execute on function public._rota_drop(jsonb, text[]), public._rota_this_week(jsonb), public._rota_for_member(text, jsonb, text, boolean) from public, anon, authenticated;
revoke execute on function public.rota_load(uuid), public.rota_save(uuid, text, jsonb) from public;
grant  execute on function public.rota_load(uuid), public.rota_save(uuid, text, jsonb) to anon, authenticated;

commit;
