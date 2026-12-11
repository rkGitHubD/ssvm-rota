-- Merge a duplicate member into an existing one (admins only).
-- Typical case: someone already in Members (e.g. a Rota Lead with no email) registers
-- in the app, which creates a second, Volunteer record. Merging keeps the existing
-- record and its role, and moves across from the duplicate:
--   * the email (the old one is kept in the notes if different), and phone/area/city
--     where the kept record has none
--   * the PIN and the Forgot-PIN security question
--   * every mention of the duplicate's id in the app's data (rota days, requests, …)
--   * feedback and sign-in history
-- then removes the duplicate and signs it out. Each change shows in the audit log.
-- Run once in the Supabase SQL editor (after audit-log.sql). Safe to re-run.

begin;

create or replace function public.rota_merge_member(p_token uuid, p_from text, p_into text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s      public.rota_sessions := _rota_session(p_token);
  v_list jsonb;
  v_from jsonb;
  v_into jsonb;
  v_new  jsonb;
  v_note text;
  r      record;
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if not s.is_admin then return jsonb_build_object('error', 'Only an admin can merge members'); end if;
  if coalesce(p_from, '') = '' or coalesce(p_into, '') = '' or p_from = p_into then
    return jsonb_build_object('error', 'Pick two different members');
  end if;

  select value into v_list from app_data where key = 'rota-members' for update;
  select m into v_from from jsonb_array_elements(coalesce(v_list, '[]')) m where m->>'id' = p_from;
  select m into v_into from jsonb_array_elements(coalesce(v_list, '[]')) m where m->>'id' = p_into;
  if v_from is null or v_into is null then return jsonb_build_object('error', 'Member not found — refresh and try again'); end if;
  if v_from->'isAdmin' = 'true'::jsonb then return jsonb_build_object('error', 'The record being removed is an admin — remove the admin tick first'); end if;

  -- The duplicate's sessions end: they sign in again as the kept record
  delete from rota_sessions where member_id = p_from;

  -- The kept record: its own name, role and admin flag; contact details filled from the duplicate
  v_note := concat_ws(E'\n', nullif(trim(coalesce(v_into->>'notes', '')), ''),
    'Merged with ' || coalesce(v_from->>'name', '') || '''s app registration on ' || to_char(now() at time zone 'Europe/London', 'DD Mon YYYY')
    || case when coalesce(v_into->>'email', '') <> '' and lower(v_into->>'email') <> lower(coalesce(v_from->>'email', ''))
                 and coalesce(v_from->>'email', '') <> ''
            then ' (previous email ' || (v_into->>'email') || ')' else '' end);
  v_new := v_into
    || jsonb_build_object('approved', true, 'notes', v_note)
    || case when coalesce(v_from->>'email', '') <> '' then jsonb_build_object('email', v_from->>'email') else '{}'::jsonb end
    || case when coalesce(v_into->>'phone', '') = '' and coalesce(v_from->>'phone', '') <> '' then jsonb_build_object('phone', v_from->>'phone') else '{}'::jsonb end
    || case when coalesce(v_into->>'area', '')  = '' and coalesce(v_from->>'area', '')  <> '' then jsonb_build_object('area',  v_from->>'area')  else '{}'::jsonb end
    || case when coalesce(v_into->>'city', '')  = '' and coalesce(v_from->>'city', '')  <> '' then jsonb_build_object('city',  v_from->>'city')  else '{}'::jsonb end;

  update app_data set value = (
    select coalesce(jsonb_agg(case when m->>'id' = p_into then v_new else m end order by i), '[]'::jsonb)
    from jsonb_array_elements(v_list) with ordinality as t(m, i) where m->>'id' <> p_from)
  where key = 'rota-members';

  -- Everything else that mentions the duplicate now points at the kept record
  for r in select key from app_data
           where key like 'rota-%' and key <> 'rota-members' and position('"' || p_from || '"' in value::text) > 0 loop
    update app_data set value = replace(value::text, '"' || p_from || '"', '"' || p_into || '"')::jsonb where key = r.key;
  end loop;

  -- PIN and security question: the ones the person just chose win
  if exists (select 1 from rota_pins where member_id = p_from) then
    delete from rota_pins where member_id = p_into;
    update rota_pins set member_id = p_into where member_id = p_from;
  end if;
  if exists (select 1 from rota_recovery where member_id = p_from) then
    delete from rota_recovery where member_id = p_into;
    update rota_recovery set member_id = p_into where member_id = p_from;
  end if;

  -- Feedback and sign-in history (where those features are set up)
  if to_regclass('public.rota_feedback') is not null then
    execute 'update public.rota_feedback set member_id = $2 where member_id = $1' using p_from, p_into;
  end if;
  if to_regclass('public.rota_feedback_given') is not null then
    execute 'delete from public.rota_feedback_given g where member_id = $1 and exists (select 1 from public.rota_feedback_given x
               where x.member_id = $2 and x.day = g.day and to_jsonb(x) - ''member_id'' = to_jsonb(g) - ''member_id'')' using p_from, p_into;
    execute 'update public.rota_feedback_given set member_id = $2 where member_id = $1' using p_from, p_into;
  end if;
  if to_regclass('public.rota_member_seen') is not null then
    execute 'insert into public.rota_member_seen (member_id, first_login, last_login, last_seen)
               select $2, first_login, last_login, last_seen from public.rota_member_seen where member_id = $1
               on conflict (member_id) do update set first_login = least(rota_member_seen.first_login, excluded.first_login),
                 last_login = greatest(rota_member_seen.last_login, excluded.last_login),
                 last_seen = greatest(rota_member_seen.last_seen, excluded.last_seen)' using p_from, p_into;
    execute 'delete from public.rota_member_seen where member_id = $1' using p_from;
  end if;

  perform _rota_audit_add(s.member_id, s.is_admin, 'server', 'Merged members', 'Members',
    'Kept ' || coalesce(v_into->>'name', p_into) || ' (' || coalesce(nullif(_rota_role_name(v_into, false), ''), 'no role') || '), removed duplicate '
    || coalesce(v_from->>'name', p_from) || ' (' || coalesce(nullif(_rota_role_name(v_from, false), ''), 'no role') || ', ' || coalesce(v_from->>'email', 'no email') || ')');

  return jsonb_build_object('ok', true, 'member', v_new);
end $$;

revoke execute on function public.rota_merge_member(uuid, text, text) from public;
grant execute on function public.rota_merge_member(uuid, text, text) to anon, authenticated;

commit;
