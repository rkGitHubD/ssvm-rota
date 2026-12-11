-- Audit log: every sign-in, sign-out, failed sign-in (with the reason), PIN change and every saved
-- change to the app's data, plus screen actions the app reports (screens opened,
-- prints, WhatsApp shares, downloads).
--
-- * Rows can only be added. No one can edit or delete them: the browser has no
--   access to the table, there is no edit/delete function, and a trigger refuses
--   UPDATE, DELETE and TRUNCATE even from the SQL editor.
-- * Sign-ins and data changes are written by the database itself (triggers), so
--   they are recorded even if someone uses an old copy of the app.
-- * Who made a change comes from their session token, never from the browser.
-- * Only admins can read it (rota_audit_list).
--
-- Run once in the Supabase SQL editor, after the other scripts. Safe to re-run.

begin;

create table if not exists public.rota_audit (
  id        bigint generated always as identity primary key,
  at        timestamptz not null default now(),
  member_id text,
  who       text not null default '',
  role      text not null default '',
  source    text not null default 'server',   -- server = recorded by the database; app = reported by the app
  action    text not null,
  area      text not null default '',
  detail    text not null default ''
);
create index if not exists rota_audit_at on public.rota_audit (at desc);
alter table public.rota_audit enable row level security;   -- no policies: functions only
revoke all on public.rota_audit from anon, authenticated;

-- Never edited, never deleted
create or replace function public._rota_audit_locked() returns trigger
language plpgsql as $$
begin
  raise exception 'The audit log cannot be changed or deleted';
end $$;
drop trigger if exists rota_audit_no_change on public.rota_audit;
create trigger rota_audit_no_change before update or delete on public.rota_audit
  for each row execute function public._rota_audit_locked();
drop trigger if exists rota_audit_no_truncate on public.rota_audit;
create trigger rota_audit_no_truncate before truncate on public.rota_audit
  for each statement execute function public._rota_audit_locked();

-- ── Who is calling ────────────────────────────────────────────────────────
-- Every app function looks up its session with _rota_session; it now also notes
-- the member for the rest of that call, so the data-change trigger knows who saved.
-- (No SET clause on purpose: a SET clause would undo the note when this returns.)
create or replace function public._rota_session(p_token uuid)
returns public.rota_sessions language plpgsql security definer as $$
declare s public.rota_sessions;
begin
  select * into s from public.rota_sessions where token = p_token and expires_at > now();
  if s.token is not null then
    perform set_config('rota.member', coalesce(s.member_id, ''), true);
    perform set_config('rota.admin', case when s.is_admin then 'yes' else '' end, true);
  end if;
  return s;
end $$;

create or replace function public._rota_member_json(p_id text) returns jsonb
language sql stable security definer set search_path = public as $$
  select m from app_data, jsonb_array_elements(value) m
  where key = 'rota-members' and m->>'id' = p_id limit 1;
$$;

create or replace function public._rota_role_name(p_m jsonb, p_admin boolean) returns text
language sql immutable as $$
  select concat_ws(' · ',
    case when p_admin or p_m->'isAdmin' = 'true'::jsonb then 'Admin' end,
    case p_m->>'role' when 'primary' then 'Rota Lead' when 'secondary' then 'Secondary'
                      when 'volunteer' then 'Volunteer' else nullif(p_m->>'role', '') end);
$$;

create or replace function public._rota_audit_add(p_member text, p_admin boolean, p_source text,
                                                  p_action text, p_area text, p_detail text)
returns void language plpgsql security definer set search_path = public as $$
declare v_m jsonb; v_who text; v_role text;
begin
  if coalesce(p_member, '') <> '' then
    v_m := _rota_member_json(p_member);
    v_who := coalesce(v_m->>'name', p_member);
    v_role := _rota_role_name(v_m, coalesce(p_admin, false));
  elsif session_user::text <> 'authenticator' then
    v_who := 'Database (SQL editor)'; v_role := '';
  else
    v_who := 'Visitor / not signed in'; v_role := '';
  end if;
  insert into rota_audit (member_id, who, role, source, action, area, detail)
  values (nullif(p_member, ''), v_who, coalesce(v_role, ''), p_source,
          left(coalesce(p_action, ''), 120), left(coalesce(p_area, ''), 120), left(coalesce(p_detail, ''), 4000));
end $$;

-- ── What changed in a saved data set ──────────────────────────────────────
create or replace function public._rota_audit_val(v jsonb) returns text
language sql immutable as $$
  select case when v is null or v = 'null'::jsonb then '—'
              when jsonb_typeof(v) = 'string' and v #>> '{}' like 'data:%' then '[file]'
              when jsonb_typeof(v) = 'string' then coalesce(nullif(left(v #>> '{}', 60), ''), '""')
              when jsonb_typeof(v) in ('array', 'object') then
                case when length(v::text) <= 60 then v::text else '[' || jsonb_typeof(v) || ']' end
              else v::text end;
$$;

-- "field: old → new" for each field that differs, looking two levels into
-- nested records and lists (PINs and security answers are never shown)
drop function if exists public._rota_audit_fields(jsonb, jsonb);
drop function if exists public._rota_audit_diff(jsonb, jsonb);
create or replace function public._rota_audit_fields(o jsonb, n jsonb, d int default 0) returns text
language plpgsql immutable as $$
begin
  return (select string_agg(k || case
      when k ~* 'pin|hash|answer' then ' changed'
      when (o->k) is null then case when jsonb_typeof(n->k) in ('object', 'array') then ' added' else ': ' || _rota_audit_val(n->k) || ' (new)' end
      when (n->k) is null then ' removed'
      when d < 2 and jsonb_typeof(o->k) = 'object' and jsonb_typeof(n->k) = 'object' then ' (' || coalesce(_rota_audit_fields(o->k, n->k, d + 1), '') || ')'
      when d < 2 and jsonb_typeof(o->k) = 'array' and jsonb_typeof(n->k) = 'array' then ' (' || _rota_audit_diff(o->k, n->k, d + 1) || ')'
      else ': ' || _rota_audit_val(o->k) || ' → ' || _rota_audit_val(n->k) end,
    ', ' order by k)
  from (select k from jsonb_object_keys(coalesce(o, '{}') || coalesce(n, '{}')) k
        where (o->k) is distinct from (n->k)) x);
end $$;

create or replace function public._rota_audit_label(e jsonb) returns text
language sql immutable as $$
  select left(coalesce(nullif(e->>'name', ''), nullif(e->>'title', ''), nullif(e->>'label', ''),
                       nullif(e->>'donor', ''), nullif(e->>'donorName', ''), nullif(e->>'memberName', ''),
                       nullif(e->>'date', ''), nullif(e->>'id', ''), nullif(e->>'key', ''), 'item'), 60);
$$;

create or replace function public._rota_audit_diff(o jsonb, n jsonb, d int default 0) returns text
language plpgsql immutable as $$
declare
  v_add text; v_del text; v_chg text; n_add int; n_del int; n_chg int;
begin
  if o is null then return 'Created'; end if;
  if n is null then return 'Removed'; end if;
  if o = n then return 'No change'; end if;
  if d > 0 and jsonb_typeof(o) = 'array' and jsonb_typeof(n) = 'array'
     and not exists (select 1 from jsonb_array_elements(o || n) e where jsonb_typeof(e) = 'object') then
    return _rota_audit_val(o) || ' → ' || _rota_audit_val(n);       -- short lists of plain values
  end if;

  if jsonb_typeof(o) = 'array' and jsonb_typeof(n) = 'array' then
    -- items with an id or key are matched by it; others by their whole value
    with oe as (select e, coalesce(e->>'id', e->>'key', md5(e::text)) k from jsonb_array_elements(o) e),
         ne as (select e, coalesce(e->>'id', e->>'key', md5(e::text)) k from jsonb_array_elements(n) e),
         a  as (select ne.e from ne where not exists (select 1 from oe where oe.k = ne.k)),
         d  as (select oe.e from oe where not exists (select 1 from ne where ne.k = oe.k)),
         c  as (select oe.e oe_, ne.e ne_ from oe join ne on oe.k = ne.k where oe.e <> ne.e)
    select (select count(*) from a), (select string_agg(_rota_audit_label(e), ', ') from (select e from a limit 10) x),
           (select count(*) from d), (select string_agg(_rota_audit_label(e), ', ') from (select e from d limit 10) x),
           (select count(*) from c), (select string_agg(_rota_audit_label(ne_) || ' (' || coalesce(_rota_audit_fields(oe_, ne_, d), '') || ')', '; ')
                                      from (select * from c limit 10) x)
      into n_add, v_add, n_del, v_del, n_chg, v_chg;
    return coalesce(nullif(concat_ws(' | ',
      case when n_add > 0 then 'Added ' || n_add || ': ' || v_add || case when n_add > 10 then ' …' else '' end end,
      case when n_del > 0 then 'Removed ' || n_del || ': ' || v_del || case when n_del > 10 then ' …' else '' end end,
      case when n_chg > 0 then 'Changed ' || n_chg || ': ' || v_chg || case when n_chg > 10 then ' …' else '' end end), ''),
      'Order changed');
  end if;

  if jsonb_typeof(o) = 'object' and jsonb_typeof(n) = 'object' then
    return case when d = 0 then 'Changed: ' else '' end || coalesce(_rota_audit_fields(o, n, d), '');
  end if;
  return 'Changed';
end $$;

-- ── Triggers ──────────────────────────────────────────────────────────────
create or replace function public._rota_audit_data() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.key not like 'rota-%' then return new; end if;
  if tg_op = 'UPDATE' and old.value = new.value then return new; end if;
  perform _rota_audit_add(current_setting('rota.member', true), current_setting('rota.admin', true) = 'yes',
    'server', 'Saved', new.key,
    _rota_audit_diff(case when tg_op = 'UPDATE' then old.value end, new.value));
  return new;
exception when others then
  return new;   -- the audit must never stop a save
end $$;
drop trigger if exists app_data_audit on public.app_data;
create trigger app_data_audit after insert or update on public.app_data
  for each row execute function public._rota_audit_data();

create or replace function public._rota_audit_session() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'INSERT' then
    perform _rota_audit_add(new.member_id, new.is_admin, 'server', 'Signed in', 'Sign-in',
      case when new.is_admin then 'Signed in with admin rights' else 'Signed in' end);
  elsif old.expires_at > now() then      -- expired sessions being tidied up are not sign-outs
    perform _rota_audit_add(old.member_id, old.is_admin, 'server', 'Signed out', 'Sign-in', 'Session ended');
  end if;
  return null;
exception when others then
  return null;
end $$;
drop trigger if exists rota_sessions_audit on public.rota_sessions;
create trigger rota_sessions_audit after insert or delete on public.rota_sessions
  for each row execute function public._rota_audit_session();

-- Failed attempts the database already counts (wrong PIN, unknown name, …)
create or replace function public._rota_audit_attempt() returns trigger
language plpgsql security definer set search_path = public as $$
declare v_kind text := split_part(new.ident, ':', 1); v_rest text := substr(new.ident, length(split_part(new.ident, ':', 1)) + 2);
begin
  if v_kind in ('login', 'register') then return null; end if;   -- recorded by rota_login / rota_register themselves
  perform _rota_audit_add(current_setting('rota.member', true), current_setting('rota.admin', true) = 'yes', 'server',
    case v_kind when 'pin' then 'Wrong current PIN'
                when 'resetfail' then 'Failed PIN reset' when 'question' then 'Forgot PIN looked up'
                when 'register' then 'Registration' when 'fb' then 'Feedback given'
                when 'vbook' then 'Visitor booking' when 'vfb' then 'Visitor feedback'
                when 'visit' then 'Visitor registered' when 'admin' then 'Admin PIN attempt'
                else 'Attempt: ' || v_kind end,
    'Sign-in', case when v_rest <> '' and v_kind in ('resetfail', 'question') then 'Typed: ' || v_rest else '' end);
  return null;
exception when others then
  return null;
end $$;
drop trigger if exists rota_events_audit on public.rota_events;
create trigger rota_events_audit after insert on public.rota_events
  for each row execute function public._rota_audit_attempt();

-- PIN set or changed (the PIN itself is never recorded)
create or replace function public._rota_audit_pin() returns trigger
language plpgsql security definer set search_path = public as $$
declare v_for jsonb := _rota_member_json(new.member_id);
begin
  if tg_op = 'UPDATE' and old.pin_hash = new.pin_hash then return null; end if;
  perform _rota_audit_add(current_setting('rota.member', true), current_setting('rota.admin', true) = 'yes', 'server',
    case when tg_op = 'INSERT' then 'PIN set' else 'PIN changed' end, 'Members',
    coalesce('For ' || (v_for->>'name'), 'For a new member being added'));
  return null;
exception when others then
  return null;
end $$;
drop trigger if exists rota_pins_audit on public.rota_pins;
create trigger rota_pins_audit after insert or update on public.rota_pins
  for each row execute function public._rota_audit_pin();

-- ── Failed sign-ins, with the reason ───────────────────────────────────────
create or replace function public._rota_audit_failed(p_typed text, p_m jsonb, p_reason text)
returns void language plpgsql security definer set search_path = public as $$
begin
  insert into rota_audit (member_id, who, role, source, action, area, detail)
  values (p_m->>'id', coalesce(p_m->>'name', 'Unknown: ' || left(coalesce(p_typed, ''), 80)),
          coalesce(_rota_role_name(p_m, false), ''), 'server', 'Failed sign-in', 'Sign-in',
          left(p_reason || ' · typed "' || coalesce(p_typed, '') || '"', 400));
exception when others then null;
end $$;

-- rota_login as in pin-reset.sql, plus a record of every failed attempt
create or replace function public.rota_login(p_ident text, p_pin text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_q    text := lower(trim(coalesce(p_ident, '')));
  v_m    jsonb;
  v_hash text;
  v_tok  uuid;
  v_adm  boolean;
begin
  if v_q = '' then return jsonb_build_object('error', 'Please enter your name or email'); end if;
  if coalesce(trim(p_pin), '') = '' then return jsonb_build_object('error', 'Please enter your PIN'); end if;

  select m into v_m from app_data, jsonb_array_elements(value) m
  where key = 'rota-members' and (lower(m->>'email') = v_q or lower(m->>'name') = v_q)
  limit 1;

  if _rota_too_many('login:' || v_q, 5, interval '15 minutes') then
    perform _rota_audit_failed(p_ident, v_m, 'Locked out: too many attempts');
    return jsonb_build_object('error', 'Too many attempts. Please wait 15 minutes and try again.');
  end if;

  if v_m is null then
    perform _rota_note('login:' || v_q);
    perform _rota_audit_failed(p_ident, null, 'No account with that name/email');
    return jsonb_build_object('error', 'No account found. Please check your name/email or sign up.');
  end if;

  select pin_hash into v_hash from rota_pins where member_id = v_m->>'id';
  if v_hash is null then
    perform _rota_audit_failed(p_ident, v_m, 'No PIN set yet');
    return jsonb_build_object('error', 'No PIN has been set for your account yet. Please ask the admin to set one.');
  end if;
  if v_hash <> extensions.crypt(trim(p_pin), v_hash) then
    perform _rota_note('login:' || v_q);
    perform _rota_audit_failed(p_ident, v_m, 'Wrong PIN');
    return jsonb_build_object('error', 'Incorrect PIN. Please try again.');
  end if;

  if v_m->>'approved' = 'rejected' then
    perform _rota_audit_failed(p_ident, v_m, 'Registration declined');
    return jsonb_build_object('error', 'Your registration was declined. Please sign up again to re-apply.');
  end if;
  if v_m->'approved' = 'false'::jsonb then
    perform _rota_audit_failed(p_ident, v_m, 'Awaiting admin approval');
    return jsonb_build_object('error', 'Your registration is pending admin approval. You will be notified once approved.');
  end if;

  v_adm := coalesce(v_m->'isAdmin' = 'true'::jsonb, false);
  delete from rota_sessions where expires_at < now();
  insert into rota_sessions (member_id, is_admin) values (v_m->>'id', v_adm) returning token into v_tok;
  return jsonb_build_object('token', v_tok,
    'needsRecovery', not exists (select 1 from rota_recovery where member_id = v_m->>'id'),
    'member', jsonb_build_object(
      'id', v_m->>'id', 'name', v_m->>'name', 'email', v_m->>'email', 'role', v_m->>'role', 'isAdmin', v_adm));
end $$;

-- ── Called by the app ─────────────────────────────────────────────────────
-- Screen actions, in batches: p_events = [{action, area, detail}], at most 50 a call
create or replace function public.rota_audit_note(p_token uuid, p_events jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token); e jsonb;
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if jsonb_typeof(p_events) <> 'array' then return jsonb_build_object('error', 'Bad list'); end if;
  for e in select * from jsonb_array_elements(p_events) limit 50 loop
    perform _rota_audit_add(s.member_id, s.is_admin, 'app',
      left(coalesce(e->>'action', ''), 120), left(coalesce(e->>'area', ''), 120), left(coalesce(e->>'detail', ''), 1000));
  end loop;
  return jsonb_build_object('ok', true);
end $$;

-- Admins only: the log between two dates (inclusive, UK time), newest first
create or replace function public.rota_audit_list(p_token uuid, p_from date, p_to date)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token);
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if not s.is_admin then return jsonb_build_object('error', 'Only admins can see the audit log'); end if;
  return jsonb_build_object('items', coalesce((
    select jsonb_agg(jsonb_build_object('id', id, 'at', at, 'who', who, 'role', role, 'source', source,
                                        'action', action, 'area', area, 'detail', detail) order by at desc, id desc)
    from (select * from rota_audit
          where at >= (coalesce(p_from, current_date - 30)::timestamp at time zone 'Europe/London')
            and at <  ((coalesce(p_to, current_date) + 1)::timestamp at time zone 'Europe/London')
          order by at desc, id desc limit 20000) x), '[]'::jsonb));
end $$;

revoke execute on function public._rota_audit_add(text, boolean, text, text, text, text),
  public._rota_audit_failed(text, jsonb, text),
  public._rota_member_json(text), public._rota_session(uuid)
  from public, anon, authenticated;
revoke execute on function public.rota_audit_note(uuid, jsonb), public.rota_audit_list(uuid, date, date) from public;
grant execute on function public.rota_audit_note(uuid, jsonb), public.rota_audit_list(uuid, date, date) to anon, authenticated;

commit;
