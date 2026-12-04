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
