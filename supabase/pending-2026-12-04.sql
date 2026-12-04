-- SSVM Rota — pending updates, 2026-12-04. Run once in the Supabase SQL editor; safe to re-run.
-- 1) Change PIN  2) Sign-in tags on Members  3) Feedback  4) Feedback forms

-- ════════ change-pin.sql ════════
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

-- ════════ member-logins.sql ════════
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

-- ════════ feedback.sql ════════
-- Feedback: members rate a finished rota day or special occasion, 1–5 stars per
-- question (questions: app data "rota-fbquestions", admin-only to change).
-- Answers live in their own table, not in app data, so members can't read them;
-- admins read them with rota_feedback_list.
-- Anonymous answers are saved with no member id or name. A separate table only
-- records that a member gave feedback for a day (one per member per day),
-- and it isn't linked to the answers.
-- Run once in the Supabase SQL editor. Safe to re-run.

begin;

create table if not exists public.rota_feedback (
  id         uuid primary key default gen_random_uuid(),
  day        date not null,
  occasion   text,
  member_id  text,                 -- null when anonymous
  name       text,                 -- null when anonymous
  answers    jsonb not null,       -- [{qid, text, score 1-5, note}]
  comment    text,
  created_at timestamptz not null default now()
);
create table if not exists public.rota_feedback_given (
  member_id text not null,
  day       date not null,
  primary key (member_id, day)
);
alter table public.rota_feedback       enable row level security;   -- no policies: RPCs only
alter table public.rota_feedback_given enable row level security;
revoke all on public.rota_feedback, public.rota_feedback_given from anon, authenticated;

create or replace function public._rota_member_flag(p_member text, p_flag text)
returns boolean language sql stable security definer set search_path = public as $$
  select coalesce(bool_or(case p_flag when 'admin' then m->'isAdmin' = 'true'::jsonb
                                      when 'approved' then coalesce(m->>'approved', 'true') not in ('false', 'rejected') end), false)
  from app_data, jsonb_array_elements(value) m
  where key = 'rota-members' and m->>'id' = p_member;
$$;

-- p_entry: {day:"YYYY-MM-DD", occasion, anonymous:bool, answers:[{qid, score, note}], comment}
create or replace function public.rota_feedback_submit(p_token uuid, p_entry jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s      public.rota_sessions := _rota_session(p_token);
  v_q    jsonb;
  v_day  date;
  v_anon boolean := coalesce((p_entry->>'anonymous')::boolean, false);
  v_ans  jsonb := '[]'::jsonb;
  v_a    jsonb;
  v_sc   int;
  v_name text;
begin
  if s.token is null or s.member_id is null then return jsonb_build_object('error', 'Please sign in with your own name to give feedback'); end if;
  if not _rota_member_flag(s.member_id, 'approved') then return jsonb_build_object('error', 'Your registration is not approved yet'); end if;
  if _rota_too_many('fb:' || s.member_id, 20, interval '1 hour') then
    return jsonb_build_object('error', 'Too many tries. Please wait a while and try again.');
  end if;
  perform _rota_note('fb:' || s.member_id);

  select value into v_q from app_data where key = 'rota-fbquestions';
  if v_q is null or coalesce((v_q->>'published')::boolean, false) is not true then
    return jsonb_build_object('error', 'Feedback is not open at the moment');
  end if;

  begin v_day := (p_entry->>'day')::date; exception when others then v_day := null; end;
  if v_day is null or v_day >= current_date or v_day < current_date - 120 then
    return jsonb_build_object('error', 'Choose a rota day from the last few months that has finished');
  end if;
  if exists (select 1 from rota_feedback_given where member_id = s.member_id and day = v_day) then
    return jsonb_build_object('error', 'You have already given feedback for this day — thank you!');
  end if;

  -- One score per published question, 1 to 5; notes optional and kept short
  for v_a in select * from jsonb_array_elements(coalesce(v_q->'questions', '[]'::jsonb)) loop
    select (x->>'score')::int into v_sc from jsonb_array_elements(coalesce(p_entry->'answers', '[]'::jsonb)) x
    where x->>'qid' = v_a->>'id' limit 1;
    if v_sc is null or v_sc < 1 or v_sc > 5 then
      return jsonb_build_object('error', 'Please give 1 to 5 stars for every question');
    end if;
    v_ans := v_ans || jsonb_build_array(jsonb_build_object('qid', v_a->>'id', 'text', v_a->>'text', 'score', v_sc,
      'note', nullif(left(trim(coalesce((select x->>'note' from jsonb_array_elements(p_entry->'answers') x where x->>'qid' = v_a->>'id' limit 1), '')), 500), '')));
  end loop;
  if jsonb_array_length(v_ans) = 0 then return jsonb_build_object('error', 'There are no questions yet'); end if;

  if not v_anon then
    select m->>'name' into v_name from app_data, jsonb_array_elements(value) m where key = 'rota-members' and m->>'id' = s.member_id;
  end if;
  insert into rota_feedback(day, occasion, member_id, name, answers, comment)
  values (v_day, left(p_entry->>'occasion', 200), case when v_anon then null else s.member_id end,
          case when v_anon then null else v_name end, v_ans, nullif(left(trim(coalesce(p_entry->>'comment', '')), 1000), ''));
  insert into rota_feedback_given(member_id, day) values (s.member_id, v_day);
  return jsonb_build_object('ok', true);
end $$;

-- Days this member has already given feedback for
create or replace function public.rota_feedback_mine(p_token uuid)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token);
begin
  if s.token is null or s.member_id is null then return jsonb_build_object('days', '[]'::jsonb); end if;
  return jsonb_build_object('days', coalesce((select jsonb_agg(to_char(day, 'YYYY-MM-DD') order by day)
    from rota_feedback_given where member_id = s.member_id), '[]'::jsonb));
end $$;

-- Admins: every answer
create or replace function public.rota_feedback_list(p_token uuid)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token);
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if not _rota_member_flag(s.member_id, 'admin') then return jsonb_build_object('error', 'Admins only'); end if;
  return jsonb_build_object('items', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'day', to_char(day, 'YYYY-MM-DD'),
    'occasion', occasion, 'name', name, 'anonymous', member_id is null, 'answers', answers, 'comment', comment, 'at', created_at)
    order by created_at desc) from rota_feedback), '[]'::jsonb));
end $$;

-- Admins: delete one answer (e.g. spam)
create or replace function public.rota_feedback_delete(p_token uuid, p_id uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token);
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if not _rota_member_flag(s.member_id, 'admin') then return jsonb_build_object('error', 'Admins only'); end if;
  delete from rota_feedback where id = p_id;
  return jsonb_build_object('ok', true);
end $$;

revoke execute on function public._rota_member_flag(text, text) from public, anon, authenticated;
revoke execute on function public.rota_feedback_submit(uuid, jsonb), public.rota_feedback_mine(uuid),
  public.rota_feedback_list(uuid), public.rota_feedback_delete(uuid, uuid) from public;
grant execute on function public.rota_feedback_submit(uuid, jsonb), public.rota_feedback_mine(uuid),
  public.rota_feedback_list(uuid), public.rota_feedback_delete(uuid, uuid) to anon, authenticated;

commit;

-- ════════ feedback-forms.sql ════════
-- Feedback with several forms. Run AFTER feedback.sql. Safe to re-run.
-- App data "rota-fbquestions" = { forms: [{ id, title, kind: "standard"|"special",
--   days: ["YYYY-MM-DD"] (special forms: the occasions it is for), questions:[{id,text}], published }] }
-- (The first version, { questions, published }, still counts as one standard form, id "standard".)
-- A member can answer each form once per rota day: on a special occasion they
-- may give both the standard form and that occasion's special form.

begin;

alter table public.rota_feedback add column if not exists form_id    text not null default 'standard';
alter table public.rota_feedback add column if not exists form_title text;
alter table public.rota_feedback_given add column if not exists form_id text not null default 'standard';
alter table public.rota_feedback_given drop constraint if exists rota_feedback_given_pkey;
alter table public.rota_feedback_given add primary key (member_id, day, form_id);

-- The form with this id from the app data, in the new shape (or the first-version form)
create or replace function public._rota_fb_form(p_form text)
returns jsonb language sql stable security definer set search_path = public as $$
  select case
    when v ? 'forms' then (select f from jsonb_array_elements(v->'forms') f where f->>'id' = coalesce(p_form, 'standard') limit 1)
    when coalesce(p_form, 'standard') = 'standard' then jsonb_build_object('id', 'standard', 'title', 'Standard feedback',
      'kind', 'standard', 'questions', coalesce(v->'questions', '[]'::jsonb), 'published', coalesce(v->'published', 'false'::jsonb))
  end
  from (select value as v from app_data where key = 'rota-fbquestions') x;
$$;

-- p_entry: {formId, day:"YYYY-MM-DD", occasion, anonymous:bool, answers:[{qid, score, note}], comment}
create or replace function public.rota_feedback_submit(p_token uuid, p_entry jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  s      public.rota_sessions := _rota_session(p_token);
  v_form jsonb;
  v_fid  text := coalesce(nullif(p_entry->>'formId', ''), 'standard');
  v_day  date;
  v_anon boolean := coalesce((p_entry->>'anonymous')::boolean, false);
  v_ans  jsonb := '[]'::jsonb;
  v_a    jsonb;
  v_sc   int;
  v_name text;
begin
  if s.token is null or s.member_id is null then return jsonb_build_object('error', 'Please sign in with your own name to give feedback'); end if;
  if not _rota_member_flag(s.member_id, 'approved') then return jsonb_build_object('error', 'Your registration is not approved yet'); end if;
  if _rota_too_many('fb:' || s.member_id, 20, interval '1 hour') then
    return jsonb_build_object('error', 'Too many tries. Please wait a while and try again.');
  end if;
  perform _rota_note('fb:' || s.member_id);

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
  if exists (select 1 from rota_feedback_given where member_id = s.member_id and day = v_day and form_id = v_fid) then
    return jsonb_build_object('error', 'You have already given this feedback for this day — thank you!');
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

  if not v_anon then
    select m->>'name' into v_name from app_data, jsonb_array_elements(value) m where key = 'rota-members' and m->>'id' = s.member_id;
  end if;
  insert into rota_feedback(day, occasion, member_id, name, answers, comment, form_id, form_title)
  values (v_day, left(p_entry->>'occasion', 200), case when v_anon then null else s.member_id end,
          case when v_anon then null else v_name end, v_ans, nullif(left(trim(coalesce(p_entry->>'comment', '')), 1000), ''),
          v_fid, left(v_form->>'title', 200));
  insert into rota_feedback_given(member_id, day, form_id) values (s.member_id, v_day, v_fid);
  return jsonb_build_object('ok', true);
end $$;

-- What this member has already answered: days (any form) and day+form pairs
create or replace function public.rota_feedback_mine(p_token uuid)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token);
begin
  if s.token is null or s.member_id is null then return jsonb_build_object('days', '[]'::jsonb, 'given', '[]'::jsonb); end if;
  return jsonb_build_object(
    'days',  coalesce((select jsonb_agg(distinct to_char(day, 'YYYY-MM-DD')) from rota_feedback_given where member_id = s.member_id), '[]'::jsonb),
    'given', coalesce((select jsonb_agg(jsonb_build_object('day', to_char(day, 'YYYY-MM-DD'), 'form', form_id))
                       from rota_feedback_given where member_id = s.member_id), '[]'::jsonb));
end $$;

create or replace function public.rota_feedback_list(p_token uuid)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare s public.rota_sessions := _rota_session(p_token);
begin
  if s.token is null then return jsonb_build_object('error', 'session'); end if;
  if not _rota_member_flag(s.member_id, 'admin') then return jsonb_build_object('error', 'Admins only'); end if;
  return jsonb_build_object('items', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'day', to_char(day, 'YYYY-MM-DD'),
    'occasion', occasion, 'name', name, 'anonymous', member_id is null, 'answers', answers, 'comment', comment, 'at', created_at,
    'form', form_id, 'formTitle', form_title)
    order by created_at desc) from rota_feedback), '[]'::jsonb));
end $$;

revoke execute on function public._rota_fb_form(text) from public, anon, authenticated;
grant execute on function public.rota_feedback_submit(uuid, jsonb), public.rota_feedback_mine(uuid),
  public.rota_feedback_list(uuid) to anon, authenticated;

commit;
