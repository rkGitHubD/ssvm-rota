-- SSVM Rota — Donor master privacy. Run AFTER sankalpam-private.sql. Safe to re-run.
-- Paste this whole file into Supabase → SQL Editor → New query → Run.
--
-- Same as sankalpam-private.sql, plus:
--  • Donors: Gift Aid address (house, postcode), the Gift Aid flag and notes go to admins only.
--  • Monthly standing orders (who gives and how much) go to admins only.
-- Everyone else still gets donor names, so Rota Leads can pick a donor on the Rota Report.

begin;

create or replace function public._rota_for_member(p_key text, p_value jsonb, p_member text, p_lead boolean default false)
returns jsonb language plpgsql stable as $$
declare
  sk   text[] := array['gothram', 'nakshatram', 'family', 'orderGothram', 'orderNakshatram'];
  priv text[] := array['contact', 'email', 'gaHouse', 'gaPostcode', 'giftAid', 'notes'];
  week text[];
begin
  if p_key = 'rota-standingorders' then
    return '[]'::jsonb;
  elsif p_key = 'rota-sponsorships' and jsonb_typeof(p_value) = 'array' then
    return (select coalesce(jsonb_agg(
      case when jsonb_typeof(a->'donations') = 'array' then a || jsonb_build_object('donations', (
        select coalesce(jsonb_agg(case when p_lead and _rota_this_week(d->'rotaDates') then d - 'contact' - 'email'
                                       else _rota_drop(d, sk || array['contact', 'email']) end order by j), '[]'::jsonb)
        from jsonb_array_elements(a->'donations') with ordinality as u(d, j)))
      else a end order by i), '[]'::jsonb)
      from jsonb_array_elements(p_value) with ordinality as t(a, i));
  elsif p_key = 'rota-donors' and jsonb_typeof(p_value) = 'array' then
    if p_lead then
      select coalesce(array_agg(distinct lower(trim(d->>'donor'))), '{}') into week
      from app_data, jsonb_array_elements(value) a, jsonb_array_elements(coalesce(a->'donations', '[]'::jsonb)) d
      where key = 'rota-sponsorships' and _rota_this_week(d->'rotaDates');
    end if;
    return (select coalesce(jsonb_agg(case when p_lead and lower(trim(x->>'name')) = any(coalesce(week, '{}')) then _rota_drop(x, priv)
                                           else _rota_drop(x, sk || priv) end order by i), '[]'::jsonb)
            from jsonb_array_elements(p_value) with ordinality as t(x, i));
  elsif p_key = 'rota-sheets' then
    return case when p_lead then p_value else _rota_drop(p_value, sk) end;
  elsif p_key = 'rota-offers' and jsonb_typeof(p_value) = 'array' then
    return (select coalesce(jsonb_agg(case when x->>'memberId' is distinct from p_member
                                            and not (p_lead and _rota_this_week(jsonb_build_array(x->'date')))
                                           then x - 'gothram' - 'nakshatram' - 'family' else x end order by i), '[]'::jsonb)
            from jsonb_array_elements(p_value) with ordinality as t(x, i));
  end if;
  return p_value;
end $$;

commit;
