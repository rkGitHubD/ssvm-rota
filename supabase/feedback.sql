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
