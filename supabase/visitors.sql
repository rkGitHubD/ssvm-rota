-- SSVM Rota — Visitors (QR code). Run AFTER donor-master-private.sql. Safe to re-run.
-- Paste this whole file into Supabase → SQL Editor → New query → Run.
--
-- A visitor scans the temple's QR code and uses the app without signing in:
--  • rota_visitor_view()      what a visitor may see: temple details, services, special days,
--                             the published temple schedule and the feedback forms. No personal data.
--  • rota_visitor_join(p)     their name, WhatsApp number / email (with their agreement), and
--                             "I'd like to volunteer". Saved in app data "rota-visitors" (admins only).
--  • rota_visitor_status(id)  whether their volunteer request has been accepted (status only).
--  • rota_visitor_book(p)     a pooja booking request, added to the bookings for Rota Leads to accept.
--  • rota_visitor_feedback(p) feedback on a rota day, saved like members' feedback.
-- Each is limited per internet address so the forms can't be flooded.
-- "rota-visitors" is never sent to non-admins.

begin;

-- The caller's internet address, as passed on by Supabase (used only for the limits above)
create or replace function public._rota_ip()
returns text language sql stable as $$
  select coalesce(nullif(trim(split_part(coalesce(nullif(current_setting('request.headers', true), '')::json->>'x-forwarded-for', ''), ',', 1)), ''), 'anon');
$$;

create or replace function public._rota_new_id(p_prefix text)
returns text language sql volatile as $$
  select p_prefix || substr(md5(random()::text || clock_timestamp()::text), 1, 12);
$$;

-- ── What a visitor sees ─────────────────────────────────────────────────────
create or replace function public.rota_visitor_view()
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'rota-config',      coalesce((select value - 'adminPin' from app_data where key = 'rota-config'), '{}'::jsonb),
    'rota-sevas',       coalesce((select value from app_data where key = 'rota-sevas'), '[]'::jsonb),
    'rota-specials',    coalesce((select value from app_data where key = 'rota-specials'), '[]'::jsonb),
    'rota-itineraries', coalesce((select jsonb_agg(x order by i) from app_data d, jsonb_array_elements(d.value) with ordinality as t(x, i)
                                  where d.key = 'rota-itineraries' and jsonb_typeof(d.value) = 'array' and x->'published' = 'true'::jsonb), '[]'::jsonb),
    'rota-fbquestions', coalesce((select value from app_data where key = 'rota-fbquestions'), '{}'::jsonb));
$$;

-- ── Stay in touch / I'd like to volunteer ───────────────────────────────────
-- p: { id (their earlier record, from their phone), name, phone, whatsapp:bool, email, weeklyEmail:bool, volunteer:bool }
create or replace function public.rota_visitor_join(p jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_ip    text    := _rota_ip();
  v_id    text    := nullif(left(trim(coalesce(p->>'id', '')), 40), '');
  v_name  text    := left(trim(coalesce(p->>'name', '')), 100);
  v_phone text    := left(trim(coalesce(p->>'phone', '')), 30);
  v_email text    := lower(left(trim(coalesce(p->>'email', '')), 120));
  v_wa    boolean := coalesce(p->'whatsapp' = 'true'::jsonb, false);
  v_we    boolean := coalesce(p->'weeklyEmail' = 'true'::jsonb, false);
  v_vol   boolean := coalesce(p->'volunteer' = 'true'::jsonb, false);
  v_list  jsonb;
  v_old   jsonb;
  v_rec   jsonb;
begin
  if v_name = '' then return jsonb_build_object('error', 'Please enter your name'); end if;
  if not (v_wa or v_we or v_vol) then return jsonb_build_object('error', 'Please tick at least one option'); end if;
  if (v_wa or v_vol) and length(regexp_replace(v_phone, '\D', '', 'g')) < 10 then
    return jsonb_build_object('error', 'Please enter your mobile number');
  end if;
  if (v_we or v_email <> '') and v_email !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then
    return jsonb_build_object('error', 'Please enter a valid email address');
  end if;
  if _rota_too_many('visit:' || v_ip, 10, interval '1 hour') then
    return jsonb_build_object('error', 'Too many tries. Please wait a while and try again.');
  end if;
  perform _rota_note('visit:' || v_ip);

  select value into v_list from app_data where key = 'rota-visitors' for update;
  v_list := case when jsonb_typeof(v_list) = 'array' then v_list else '[]'::jsonb end;
  if v_id is not null then
    select x into v_old from jsonb_array_elements(v_list) x where x->>'id' = v_id limit 1;
  end if;

  v_rec := coalesce(v_old, '{}'::jsonb) || jsonb_build_object(
    'id', coalesce(v_old->>'id', _rota_new_id('v')), 'name', v_name, 'phone', v_phone, 'email', v_email,
    'whatsapp', v_wa, 'weeklyEmail', v_we, 'updatedAt', now());
  if v_old is null then v_rec := v_rec || jsonb_build_object('joinedAt', now(), 'via', 'qr'); end if;
  if v_vol and coalesce(v_old->>'volunteer', '') not in ('pending', 'accepted') then
    v_rec := v_rec || jsonb_build_object('volunteer', 'pending', 'volunteerAskedAt', now());
  end if;

  if v_old is null then
    v_list := v_list || jsonb_build_array(v_rec);
  else
    v_list := (select jsonb_agg(case when x->>'id' = v_rec->>'id' then v_rec else x end order by i)
               from jsonb_array_elements(v_list) with ordinality as t(x, i));
  end if;
  insert into app_data (key, value) values ('rota-visitors', v_list)
  on conflict (key) do update set value = excluded.value;
  return jsonb_build_object('ok', true, 'id', v_rec->>'id', 'volunteer', v_rec->>'volunteer');
end $$;

-- Only the volunteer status, for the visitor's own record
create or replace function public.rota_visitor_status(p_id text)
returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce((select jsonb_build_object('found', true, 'volunteer', x->>'volunteer')
                   from app_data d, jsonb_array_elements(d.value) as t(x)
                   where d.key = 'rota-visitors' and jsonb_typeof(d.value) = 'array' and x->>'id' = p_id limit 1),
                  jsonb_build_object('found', false));
$$;

-- ── Pooja booking request from a visitor ────────────────────────────────────
-- p: { visitorId, name, phone, email, date "YYYY-MM-DD", occasion, payMethod, item:{id}, gothram, nakshatram, family, notes }
create or replace function public.rota_visitor_book(p jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_ip   text := _rota_ip();
  v_sv   jsonb;
  v_date date;
  v_rec  jsonb;
  v_list jsonb;
begin
  if length(p::text) > 8000 then return jsonb_build_object('error', 'That booking is too long'); end if;
  if _rota_too_many('vbook:' || v_ip, 5, interval '1 hour') then
    return jsonb_build_object('error', 'Too many bookings from here. Please wait a while or contact the temple.');
  end if;
  select t.sv into v_sv from app_data d, jsonb_array_elements(d.value) as t(sv)
  where d.key = 'rota-sevas' and jsonb_typeof(d.value) = 'array' and t.sv->>'id' = p->'item'->>'id' limit 1;
  if v_sv is null then return jsonb_build_object('error', 'Choose a service'); end if;
  begin v_date := (p->>'date')::date; exception when others then v_date := null; end;
  if v_date is null or v_date < current_date or v_date > current_date + 400 then
    return jsonb_build_object('error', 'Choose a date from today onwards');
  end if;
  if trim(coalesce(p->>'name', '')) = '' then return jsonb_build_object('error', 'Enter your name'); end if;
  if length(regexp_replace(coalesce(p->>'phone', ''), '\D', '', 'g')) < 7 then return jsonb_build_object('error', 'Enter a phone number'); end if;
  if coalesce(p->>'email', '') !~ '^\S+@\S+\.\S+$' then return jsonb_build_object('error', 'Enter a valid email'); end if;
  perform _rota_note('vbook:' || v_ip);

  v_rec := jsonb_build_object(
    'id', _rota_new_id('b'), 'type', 'booking', 'memberId', null, 'visitor', true,
    'visitorId', nullif(left(coalesce(p->>'visitorId', ''), 40), ''),
    'name', left(trim(p->>'name'), 100), 'phone', left(trim(p->>'phone'), 30), 'email', left(trim(p->>'email'), 120),
    'date', to_char(v_date, 'YYYY-MM-DD'), 'occasion', left(trim(coalesce(p->>'occasion', '')), 100),
    'payMethod', case when p->>'payMethod' in ('temple', 'online') then p->>'payMethod' else 'temple' end,
    'item', jsonb_build_object('kind', 'service', 'id', v_sv->>'id', 'name', v_sv->>'name', 'charge', coalesce(v_sv->>'charge', '')),
    'amount', '', 'gothram', left(trim(coalesce(p->>'gothram', '')), 100), 'nakshatram', left(trim(coalesce(p->>'nakshatram', '')), 100),
    'family', case when jsonb_typeof(p->'family') = 'array' and jsonb_array_length(p->'family') <= 20 then p->'family' else '[]'::jsonb end,
    'keepDetails', false, 'notes', left(trim(coalesce(p->>'notes', '')), 500),
    'status', 'pending', 'createdAt', now());

  select value into v_list from app_data where key = 'rota-offers' for update;
  v_list := case when jsonb_typeof(v_list) = 'array' then v_list else '[]'::jsonb end;
  insert into app_data (key, value) values ('rota-offers', v_list || jsonb_build_array(v_rec))
  on conflict (key) do update set value = excluded.value;
  return jsonb_build_object('ok', true, 'id', v_rec->>'id');
end $$;

-- ── Feedback from a visitor (same checks as members' feedback) ──────────────
-- p_entry: {formId, day, occasion, anonymous, name, answers:[{qid, score, note}], comment}
create or replace function public.rota_visitor_feedback(p_entry jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_ip   text := _rota_ip();
  v_form jsonb;
  v_fid  text := coalesce(nullif(p_entry->>'formId', ''), 'standard');
  v_day  date;
  v_anon boolean := coalesce(p_entry->'anonymous' = 'true'::jsonb, false);
  v_ans  jsonb := '[]'::jsonb;
  v_a    jsonb;
  v_sc   int;
  v_name text := nullif(left(trim(coalesce(p_entry->>'name', '')), 100), '');
begin
  if _rota_too_many('vfb:' || v_ip, 10, interval '1 hour') then
    return jsonb_build_object('error', 'Too many tries. Please wait a while and try again.');
  end if;
  perform _rota_note('vfb:' || v_ip);

  v_form := _rota_fb_form(v_fid);
  if v_form is null or coalesce((v_form->>'published')::boolean, false) is not true then
    return jsonb_build_object('error', 'This feedback form is not open at the moment');
  end if;
  begin v_day := (p_entry->>'day')::date; exception when others then v_day := null; end;
  if v_day is null or v_day >= current_date or v_day < current_date - 120 then
    return jsonb_build_object('error', 'Choose a rota day from the last few months that has finished');
  end if;
  if v_form->>'kind' = 'special' and not coalesce(v_form->'days', '[]'::jsonb) ? to_char(v_day, 'YYYY-MM-DD') then
    return jsonb_build_object('error', 'This form is for a different occasion');
  end if;

  for v_a in select * from jsonb_array_elements(coalesce(v_form->'questions', '[]'::jsonb)) loop
    select (x->>'score')::int into v_sc from jsonb_array_elements(coalesce(p_entry->'answers', '[]'::jsonb)) x
    where x->>'qid' = v_a->>'id' limit 1;
    if v_sc is null or v_sc < 1 or v_sc > 5 then
      return jsonb_build_object('error', 'Please give 1 to 5 stars for every question');
    end if;
    v_ans := v_ans || jsonb_build_array(jsonb_build_object('qid', v_a->>'id', 'text', v_a->>'text', 'score', v_sc,
      'note', nullif(left(trim(coalesce((select x->>'note' from jsonb_array_elements(p_entry->'answers') x where x->>'qid' = v_a->>'id' limit 1), '')), 500), '')));
  end loop;
  if jsonb_array_length(v_ans) = 0 then return jsonb_build_object('error', 'This form has no questions yet'); end if;

  insert into rota_feedback(day, occasion, member_id, name, answers, comment, form_id, form_title)
  values (v_day, left(p_entry->>'occasion', 200), null,
          case when v_anon or v_name is null then null else v_name || ' (visitor)' end, v_ans,
          nullif(left(trim(coalesce(p_entry->>'comment', '')), 1000), ''), v_fid, left(v_form->>'title', 200));
  return jsonb_build_object('ok', true);
end $$;

-- ── Members (not admins) never receive the visitors list ────────────────────
-- Same as donor-master-private.sql, plus the "rota-visitors" line.
create or replace function public._rota_for_member(p_key text, p_value jsonb, p_member text, p_lead boolean default false)
returns jsonb language plpgsql stable as $$
declare
  sk   text[] := array['gothram', 'nakshatram', 'family', 'orderGothram', 'orderNakshatram'];
  priv text[] := array['contact', 'email', 'gaHouse', 'gaPostcode', 'giftAid', 'notes'];
  week text[];
begin
  if p_key = 'rota-standingorders' or p_key = 'rota-visitors' then
    return '[]'::jsonb;
  elsif p_key = 'rota-sponsorships' and jsonb_typeof(p_value) = 'array' then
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
    return (select coalesce(jsonb_agg(case when p_lead and lower(trim(x->>'name')) = any(coalesce(week, '{}')) then _rota_drop(x, priv)
                                           else _rota_drop(x, sk || priv) end order by i), '[]'::jsonb)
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

revoke execute on function public._rota_ip(), public._rota_new_id(text) from public, anon, authenticated;
revoke execute on function public.rota_visitor_view(), public.rota_visitor_join(jsonb), public.rota_visitor_status(text),
  public.rota_visitor_book(jsonb), public.rota_visitor_feedback(jsonb) from public;
grant  execute on function public.rota_visitor_view(), public.rota_visitor_join(jsonb), public.rota_visitor_status(text),
  public.rota_visitor_book(jsonb), public.rota_visitor_feedback(jsonb) to anon, authenticated;

commit;
