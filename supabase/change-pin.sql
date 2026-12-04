-- Members change their own PIN from the app (tap your name, top right).
-- Needs the current PIN; 5 wrong tries in 15 minutes locks it for a while.
-- The new PIN is stored hashed, and the member's other devices are signed out.
-- Run once in the Supabase SQL editor. Safe to re-run.

begin;

create or replace function public.rota_change_pin(p_token uuid, p_current text, p_new text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s      public.rota_sessions := _rota_session(p_token);
  v_hash text;
  v_new  text := trim(coalesce(p_new, ''));
begin
  if s.token is null or s.member_id is null then return jsonb_build_object('error', 'Please sign in again'); end if;
  if _rota_too_many('pin:' || s.member_id, 5, interval '15 minutes') then
    return jsonb_build_object('error', 'Too many attempts. Please wait 15 minutes and try again.');
  end if;
  if v_new !~ '^[0-9]{4,8}$' then return jsonb_build_object('error', 'The new PIN must be 4 to 8 digits'); end if;

  select pin_hash into v_hash from rota_pins where member_id = s.member_id;
  if v_hash is null or v_hash <> extensions.crypt(trim(coalesce(p_current, '')), v_hash) then
    perform _rota_note('pin:' || s.member_id);
    return jsonb_build_object('error', 'Your current PIN is not right');
  end if;
  if v_new = trim(p_current) then return jsonb_build_object('error', 'The new PIN is the same as the current one'); end if;

  perform _rota_set_pin(s.member_id, v_new);
  delete from rota_sessions where member_id = s.member_id and token <> s.token;   -- other devices sign in again
  return jsonb_build_object('ok', true);
end $$;

revoke execute on function public.rota_change_pin(uuid, text, text) from public;
grant execute on function public.rota_change_pin(uuid, text, text) to anon, authenticated;

commit;
