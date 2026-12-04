-- Members screen: show admins who has signed in to the app, and when.
-- Sessions are deleted when they expire, so a small table keeps each member's
-- first and last sign-in and when they were last seen. Triggers on
-- rota_sessions fill it; nothing else changes. rota_member_logins is for
-- admins only (the member's current isAdmin flag).
-- Run once in the Supabase SQL editor. Safe to re-run.

begin;

create table if not exists public.rota_member_seen (
  member_id   text primary key,
  first_login timestamptz not null default now(),
  last_login  timestamptz not null default now(),
  last_seen   timestamptz
);
alter table public.rota_member_seen enable row level security;   -- no policies: RPCs only
revoke all on public.rota_member_seen from anon, authenticated;

create or replace function public._rota_note_login() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.member_id is null then return new; end if;
  if tg_op = 'INSERT' then
    insert into rota_member_seen(member_id, first_login, last_login, last_seen)
    values (new.member_id, now(), now(), now())
    on conflict (member_id) do update set last_login = now(), last_seen = now();
  elsif new.last_seen is distinct from old.last_seen and new.last_seen is not null then
    insert into rota_member_seen(member_id, first_login, last_login, last_seen)
    values (new.member_id, new.last_seen, new.last_seen, new.last_seen)
    on conflict (member_id) do update set last_seen = greatest(rota_member_seen.last_seen, excluded.last_seen);
  end if;
  return new;
end $$;

drop trigger if exists rota_sessions_note_login on public.rota_sessions;
create trigger rota_sessions_note_login after insert or update of last_seen on public.rota_sessions
  for each row execute function public._rota_note_login();

-- Sessions open right now count as signed in (sign-in time = 12 hours before expiry)
insert into public.rota_member_seen(member_id, first_login, last_login, last_seen)
select member_id, min(expires_at) - interval '12 hours', max(expires_at) - interval '12 hours', max(last_seen)
from public.rota_sessions where member_id is not null group by member_id
on conflict (member_id) do nothing;

create or replace function public.rota_member_logins(p_token uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s public.rota_sessions := _rota_session(p_token);
  v_admin boolean;
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  select coalesce(bool_or(m->'isAdmin' = 'true'::jsonb), false) into v_admin
  from app_data, jsonb_array_elements(value) m
  where key = 'rota-members' and m->>'id' = s.member_id;
  if not v_admin then return jsonb_build_object('error', 'Admins only'); end if;
  return jsonb_build_object('logins', coalesce((
    select jsonb_object_agg(member_id, jsonb_build_object('first', first_login, 'last', last_login, 'seen', last_seen))
    from rota_member_seen), '{}'::jsonb));
end $$;

revoke execute on function public.rota_member_logins(uuid) from public;
grant execute on function public.rota_member_logins(uuid) to anon, authenticated;
revoke execute on function public._rota_note_login() from public, anon, authenticated;

commit;
