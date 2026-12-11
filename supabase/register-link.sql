-- Registration as a request; the admin says who it is.
--
-- Anyone can Register with their own full name, email and phone. That no longer
-- creates a member: it waits in rota_signups (PIN and security answers hashed).
-- There is no user name on the form: an existing member keeps the user name the admin
-- gave them; for a new volunteer the admin sets it when approving.
-- In Requests the admin sees it and picks who it is:
--   * an existing member → that record gets their full name, email, phone, PIN and
--     security question. Its id, user name, role (Rota Lead / Secondary / …) and rota
--     places stay as they are: the user name is the admin's.
--   * a new volunteer    → added as a new member with the user name they chose
--     (the admin can adjust it if it's taken)
--   * decline            → dropped
-- The app pre-selects a possible match (same phone, or a matching user name); the admin decides.
-- Also: only an admin can change a member's name (not the member, not a Rota Lead).
-- Removes rota_merge_member and rota_claims if an earlier draft was run.
--
-- Run once in the Supabase SQL editor, AFTER audit-log.sql. Safe to re-run.
-- (This file now holds the current rota_register and rota_login.)

begin;

do $$ begin
  if to_regproc('public._rota_audit_failed') is null then
    raise exception 'Run supabase/audit-log.sql first, then this file';
  end if;
end $$;

drop function if exists public.rota_merge_member(uuid, text, text);
drop function if exists public.rota_claims_list(uuid);
drop function if exists public.rota_claim_resolve(uuid, text, text);
drop table if exists public.rota_claims;

create table if not exists public.rota_signups (
  id          uuid primary key default gen_random_uuid(),
  name        text not null,
  email       text not null,
  phone       text not null default '',
  area        text not null default '',
  city        text not null default '',
  pin_hash    text not null,
  question    text not null,
  answer_hash text not null,
  dob_hash    text not null,
  at          timestamptz not null default now()
);
alter table public.rota_signups add column if not exists member_id text;   -- a possible match in Members (only a suggestion)
create unique index if not exists rota_signups_email on public.rota_signups (lower(email));
alter table public.rota_signups enable row level security;   -- no policies: functions only
revoke all on public.rota_signups from anon, authenticated;

create or replace function public._rota_digits10(p text) returns text
language sql immutable as $$
  select case when length(regexp_replace(coalesce(p, ''), '\D', '', 'g')) >= 10
              then right(regexp_replace(p, '\D', '', 'g'), 10) else '' end;
$$;

-- ── Register: a request for the admin ──────────────────────────────────────
create or replace function public.rota_register(p jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_name  text := trim(coalesce(p->>'name', ''));
  v_email text := lower(trim(coalesce(p->>'email', '')));
  v_pin   text := trim(coalesce(p->>'pin', ''));
  v_bad   text := _rota_recovery_problem(p->>'question', p->>'answer', p->>'dob');
  v_mid   text;
begin
  if v_name = '' then return jsonb_build_object('error', 'Full name is required'); end if;
  if v_email !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then return jsonb_build_object('error', 'Please enter a valid email address'); end if;
  if length(v_pin) < 4 then return jsonb_build_object('error', 'PIN must be at least 4 digits'); end if;
  if v_bad is not null then return jsonb_build_object('error', v_bad); end if;
  if _rota_too_many('register', 30, interval '1 hour') then
    return jsonb_build_object('error', 'Too many registrations right now. Please try again later.');
  end if;
  perform _rota_note('register');

  if exists (select 1 from app_data, jsonb_array_elements(value) m
             where key = 'rota-members' and lower(m->>'email') = v_email and m->>'approved' is distinct from 'rejected') then
    return jsonb_build_object('error', 'An account with this email already exists. Please sign in instead (use Forgot PIN if needed).');
  end if;

  -- Possible match for the admin: same phone, or their full name is a member's user name
  select m->>'id' into v_mid from app_data, jsonb_array_elements(value) with ordinality as t(m, i)
  where key = 'rota-members' and m->>'approved' is distinct from 'rejected'
    and ((_rota_digits10(p->>'phone') <> '' and _rota_digits10(m->>'phone') = _rota_digits10(p->>'phone'))
         or _rota_norm(m->>'name') = _rota_norm(v_name))
  order by (_rota_digits10(p->>'phone') <> '' and _rota_digits10(m->>'phone') = _rota_digits10(p->>'phone')) desc,
           (coalesce(m->>'email', '') = '') desc, i
  limit 1;

  insert into rota_signups (name, member_id, email, phone, area, city, pin_hash, question, answer_hash, dob_hash)
  values (v_name, v_mid, v_email, trim(coalesce(p->>'phone', '')), trim(coalesce(p->>'area', '')), trim(coalesce(p->>'city', '')),
          extensions.crypt(v_pin, extensions.gen_salt('bf')), trim(p->>'question'),
          extensions.crypt(_rota_norm(p->>'answer'), extensions.gen_salt('bf')),
          extensions.crypt((p->>'dob')::date::text, extensions.gen_salt('bf')))
  on conflict (lower(email)) do update set name = excluded.name, member_id = excluded.member_id, phone = excluded.phone, area = excluded.area,
    city = excluded.city, pin_hash = excluded.pin_hash, question = excluded.question,
    answer_hash = excluded.answer_hash, dob_hash = excluded.dob_hash, at = now();
  perform _rota_audit_add(null, false, 'server', 'Registered', 'Members', v_name || ' (' || v_email || ')'
    || ' — waiting for admin');
  return jsonb_build_object('ok', true);
end $$;

-- ── Admin: waiting registrations ('suggest' = a possible match in Members) ──
create or replace function public.rota_signups_list(p_token uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token);
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if not s.is_admin then return jsonb_build_object('error', 'Only an admin can see registrations'); end if;
  return jsonb_build_object('items', coalesce((
    select jsonb_agg(jsonb_build_object('id', r.id, 'name', r.name, 'existing', r.member_id is not null, 'email', r.email, 'phone', r.phone,
                                        'area', r.area, 'city', r.city, 'at', r.at,
                                        'suggest', r.member_id) order by r.at)
    from rota_signups r), '[]'::jsonb));
end $$;

-- p_action: 'link' (p_member = the existing member it is) · 'new' (p_username = the user name the admin gives) · 'decline'
drop function if exists public.rota_signup_resolve(uuid, uuid, text, text);
create or replace function public.rota_signup_resolve(p_token uuid, p_id uuid, p_action text, p_member text default null, p_username text default null)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s    public.rota_sessions := _rota_session(p_token);
  r    public.rota_signups;
  v_m  jsonb;
  v_id text;
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if not s.is_admin then return jsonb_build_object('error', 'Only an admin can approve registrations'); end if;
  select * into r from rota_signups where id = p_id for update;
  if r.id is null then return jsonb_build_object('error', 'That registration has already been dealt with'); end if;
  if p_action not in ('link', 'new', 'decline') then return jsonb_build_object('error', 'Unknown action'); end if;

  if p_action = 'link' then
    select m into v_m from app_data, jsonb_array_elements(value) m where key = 'rota-members' and m->>'id' = p_member;
    if v_m is null then return jsonb_build_object('error', 'Choose who this is'); end if;
    if v_m->'isAdmin' = 'true'::jsonb and lower(coalesce(v_m->>'email', '')) <> lower(r.email) and coalesce(v_m->>'email', '') <> '' then
      return jsonb_build_object('error', v_m->>'name' || ' is an admin with a different email — change it in Members first if this is really them');
    end if;
  end if;
  if p_action <> 'decline' and exists (select 1 from app_data, jsonb_array_elements(value) m
      where key = 'rota-members' and lower(m->>'email') = lower(r.email) and m->>'id' is distinct from p_member
        and m->>'approved' is distinct from 'rejected') then
    return jsonb_build_object('error', 'Another member already uses ' || r.email);
  end if;

  if p_action = 'link' then
    v_id := p_member;
    update app_data set value = (
      select jsonb_agg(case when m->>'id' = v_id then m
          || jsonb_build_object('email', r.email, 'approved', true, 'fullName', r.name)
          || case when r.phone <> '' then jsonb_build_object('phone', r.phone) else '{}'::jsonb end
          || case when coalesce(m->>'area', '')  = '' and r.area  <> '' then jsonb_build_object('area',  r.area)  else '{}'::jsonb end
          || case when coalesce(m->>'city', '')  = '' and r.city  <> '' then jsonb_build_object('city',  r.city)  else '{}'::jsonb end
        else m end order by i)
      from jsonb_array_elements(value) with ordinality as t(m, i))
    where key = 'rota-members';
  elsif p_action = 'new' then
    if coalesce(trim(p_username), '') = '' then return jsonb_build_object('error', 'Give them a user name'); end if;
    if exists (select 1 from app_data, jsonb_array_elements(value) m
               where key = 'rota-members' and lower(m->>'name') = lower(trim(p_username))) then
      return jsonb_build_object('error', 'There is already a member called ' || trim(p_username) || ' — choose another user name');
    end if;
    v_id := substr(md5(random()::text || clock_timestamp()::text), 1, 7);
    insert into app_data (key, value) values ('rota-members', '[]') on conflict (key) do nothing;
    update app_data set value = value || jsonb_build_array(jsonb_build_object(
      'id', v_id, 'name', trim(p_username), 'fullName', r.name, 'email', r.email, 'phone', r.phone, 'area', r.area, 'city', r.city,
      'role', 'volunteer', 'approved', true, 'notes', 'Self sign-up'))
    where key = 'rota-members';
  end if;

  if p_action <> 'decline' then
    insert into rota_pins (member_id, pin_hash) values (v_id, r.pin_hash)
    on conflict (member_id) do update set pin_hash = excluded.pin_hash;
    insert into rota_recovery (member_id, question, answer_hash, dob_hash) values (v_id, r.question, r.answer_hash, r.dob_hash)
    on conflict (member_id) do update set question = excluded.question, answer_hash = excluded.answer_hash,
                                          dob_hash = excluded.dob_hash, updated_at = now();
    delete from rota_sessions where member_id = v_id;   -- an old PIN stops working: sign in again
  end if;
  delete from rota_signups where id = p_id;
  perform _rota_audit_add(s.member_id, s.is_admin, 'server',
    case p_action when 'link' then 'Registration approved' when 'new' then 'Registration approved (new)' else 'Registration declined' end,
    'Members', r.name || ' (' || r.email || ')' || case p_action when 'link' then ' signs in as ' || (v_m->>'name') || ' (' || coalesce(nullif(_rota_role_name(v_m, false), ''), 'member') || ')'
                                                                when 'new' then ' added as a new volunteer, user name ' || trim(p_username) else '' end);
  return jsonb_build_object('ok', true);
end $$;

-- ── Only an admin changes a member's name ──────────────────────────────────
-- Any other save (the member themselves, a Rota Lead in Members) keeps every
-- existing member's name as it was. New members can still be added with a name.
drop trigger if exists app_data_keep_own_name on public.app_data;
drop function if exists public._rota_keep_own_name();
create or replace function public._rota_keep_names() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  -- only saves by a signed-in member who isn't an admin (the SQL editor is left alone)
  if new.key <> 'rota-members' or coalesce(current_setting('rota.member', true), '') = '' or current_setting('rota.admin', true) = 'yes'
     or jsonb_typeof(old.value) <> 'array' or jsonb_typeof(new.value) <> 'array' then return new; end if;
  new.value := (select coalesce(jsonb_agg(case when o.name is not null and n.m->>'name' is distinct from o.name
                                               then n.m || jsonb_build_object('name', o.name) else n.m end order by n.i), '[]'::jsonb)
                from jsonb_array_elements(new.value) with ordinality as n(m, i)
                left join lateral (select x->>'name' as name from jsonb_array_elements(old.value) x
                                   where x->>'id' = n.m->>'id' limit 1) o on true);
  return new;
end $$;
drop trigger if exists app_data_keep_names on public.app_data;
create trigger app_data_keep_names before update on public.app_data
  for each row execute function public._rota_keep_names();

-- ── Sign-in: as in audit-log.sql, plus "waiting for approval" for sign-up requests ──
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

  if v_m is null and exists (select 1 from rota_signups where lower(email) = v_q) then
    perform _rota_audit_failed(p_ident, null, 'Registration waiting for admin');
    return jsonb_build_object('error', 'Your registration is waiting for the admin''s approval. You''ll be able to sign in once it''s approved.');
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

revoke execute on function public._rota_digits10(text) from public, anon, authenticated;
revoke execute on function public.rota_signups_list(uuid), public.rota_signup_resolve(uuid, uuid, text, text, text) from public;
grant execute on function public.rota_register(jsonb), public.rota_login(text, text),
  public.rota_signups_list(uuid), public.rota_signup_resolve(uuid, uuid, text, text, text) to anon, authenticated;

commit;
