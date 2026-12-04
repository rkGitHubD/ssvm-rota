-- Active users: who has the app open.
-- Each signed-in app calls rota_presence every 30 seconds while it is on screen,
-- which stamps its session's last_seen. The same call returns the members seen
-- in the last hour (newest first):
--   admins     → everyone
--   Rota Leads → Secondary members and Volunteers only (never admins)
--   others     → an empty list
-- Run once in the Supabase SQL editor. Safe to re-run.

begin;

alter table public.rota_sessions add column if not exists last_seen timestamptz;

create or replace function public.rota_presence(p_token uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s public.rota_sessions := _rota_session(p_token);
  v_admin boolean;
  v_lead  boolean;
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  update rota_sessions set last_seen = now() where token = s.token;

  -- What the member is right now (from their record, not from when they signed in)
  select coalesce(bool_or(m->'isAdmin' = 'true'::jsonb), false), coalesce(bool_or(m->>'role' = 'primary'), false)
    into v_admin, v_lead
  from app_data, jsonb_array_elements(value) m
  where key = 'rota-members' and m->>'id' = s.member_id;
  if not (v_admin or v_lead) then return jsonb_build_object('users', '[]'::jsonb); end if;

  return jsonb_build_object('users', coalesce((
    select jsonb_agg(jsonb_build_object('id', x.member_id, 'name', coalesce(mm.m->>'name', '?'),
             'role', mm.m->>'role', 'isAdmin', coalesce(mm.m->'isAdmin' = 'true'::jsonb, false),
             'secondsAgo', extract(epoch from now() - x.seen)::int) order by x.seen desc)
    from (select member_id, max(last_seen) as seen from rota_sessions
          where last_seen > now() - interval '1 hour' and member_id is not null
          group by member_id) x
    left join lateral (select m from app_data, jsonb_array_elements(value) m
                       where key = 'rota-members' and m->>'id' = x.member_id limit 1) mm on true
    where v_admin or (mm.m->>'role' in ('secondary', 'volunteer') and coalesce(mm.m->'isAdmin' <> 'true'::jsonb, true))
  ), '[]'::jsonb));
end $$;

revoke execute on function public.rota_presence(uuid) from public;
grant execute on function public.rota_presence(uuid) to anon, authenticated;

commit;
