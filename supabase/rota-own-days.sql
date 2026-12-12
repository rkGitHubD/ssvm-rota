-- Rota Leads change only their own rota days.
--
-- The app saves the whole rota at once. When anyone who isn't an admin saves it,
-- each rota day is checked against what's stored:
--   * a day where they are the lead (or one of the leads): their changes are kept
--   * any other day: the stored day is kept, and only their own entries are taken
--     from what they sent — their volunteer requests, their offers to help with an
--     activity (and replies to questions about them), and confirming a week they're on.
-- This also stops an out-of-date screen overwriting another lead's day.
-- Admins are not limited. Nothing is refused: other changes are just not taken.
--
-- Run once in the Supabase SQL editor, after audit-log.sql. Safe to re-run.

begin;

do $$ begin
  if to_regproc('public._rota_audit_add') is null then
    raise exception 'Run supabase/audit-log.sql first, then this file';
  end if;
end $$;

-- Someone else's day: the stored day, plus only this member's own entries from what they sent
create or replace function public._rota_day_merge(o jsonb, n jsonb, p_me text) returns jsonb
language sql immutable as $$
  select coalesce(o, '{}'::jsonb)
    || jsonb_build_object(
         'slotRequests', coalesce((select jsonb_agg(x) from (
             select x from jsonb_array_elements(coalesce(o->'slotRequests', '[]')) x where x->>'memberId' is distinct from p_me
             union all
             select x from jsonb_array_elements(coalesce(n->'slotRequests', '[]')) x where x->>'memberId' = p_me) t), '[]'::jsonb),
         'actInterest', coalesce((select jsonb_object_agg(k, v) from (
             select k, v from jsonb_each(coalesce(o->'actInterest', '{}')) e(k, v)
             where v->>'memberId' is distinct from p_me and not ((coalesce(n->'actInterest', '{}')->k)->>'memberId' = p_me)
             union all
             select k, v from jsonb_each(coalesce(n->'actInterest', '{}')) e(k, v) where v->>'memberId' = p_me) t), '{}'::jsonb))
    -- confirming a week they're on
    || case when coalesce(o->>'lead', '') = p_me and n ? 'leadConfirmed' then jsonb_build_object('leadConfirmed', n->'leadConfirmed') else '{}'::jsonb end
    || case when coalesce(o->'secondary', '[]') ? p_me and n ? 'secondaryConfirmed' then jsonb_build_object('secondaryConfirmed', n->'secondaryConfirmed') else '{}'::jsonb end;
$$;

create or replace function public._rota_own_days() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  v_me   text := coalesce(current_setting('rota.member', true), '');
  v_keys text[];
  k      text;
  o      jsonb;
  n      jsonb;
  v_out  jsonb;
  v_kept int := 0;
begin
  if new.key <> 'rota-rotas' or v_me = '' or current_setting('rota.admin', true) = 'yes'
     or jsonb_typeof(new.value) <> 'object' or jsonb_typeof(old.value) <> 'object' then return new; end if;

  v_out := old.value;
  select array_agg(distinct x) into v_keys from (
    select jsonb_object_keys(new.value) x
    union select jsonb_object_keys(old.value)) t;

  foreach k in array coalesce(v_keys, '{}') loop
    o := old.value->k;
    n := new.value->k;
    continue when o is not distinct from n;
    if o is not null and (o->>'lead' = v_me or coalesce(o->'primary', '[]') ? v_me) then
      -- their own day: take it as sent (removing their own day needs an admin)
      if n is not null then v_out := jsonb_set(v_out, array[k], n); end if;
    elsif n is null then
      v_kept := v_kept + 1;   -- removing someone else's day needs an admin: keep it
    else
      -- someone else's day: keep it as stored, apart from their own entries
      v_out := jsonb_set(v_out, array[k], _rota_day_merge(o, n, v_me));
      if _rota_day_merge(o, n, v_me) is distinct from coalesce(n, '{}'::jsonb) then v_kept := v_kept + 1; end if;
    end if;
  end loop;

  if v_kept > 0 then
    perform _rota_audit_add(v_me, false, 'server', 'Rota change not taken', 'Rota days',
      v_kept || ' other lead''s rota day' || case when v_kept = 1 then '' else 's' end || ' kept as stored (only their own entries taken)');
  end if;
  new.value := v_out;
  return new;
end $$;

drop trigger if exists app_data_rota_own_days on public.app_data;
create trigger app_data_rota_own_days before update on public.app_data   -- saves are insert … on conflict update: the update step sees what's stored
  for each row execute function public._rota_own_days();

commit;
