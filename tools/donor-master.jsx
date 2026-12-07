// ─── Revenue streams and the Donor master ────────────────────────────────────
// Four ways money comes in. Each counts towards a line of the year's budget, chosen in
// Finance → Revenue streams (config.revenueStreams = { so, rota, occasion, sponsor }: a line
// category, "" = not counted). An occasion with its own budget counts there first;
// a sponsorship linked to a budget on its form counts there.
const REVENUE_STREAMS = [
  { key:"so",       icon:"🏦", label:"Monthly standing orders", short:"Standing order", where:"Finance → Monthly standing orders" },
  { key:"rota",     icon:"📋", label:"Weekly rota",             short:"Weekly rota",    where:"Archana, donations and hundi on the Rota Report" },
  { key:"occasion", icon:"🪔", label:"Big & special occasions", short:"Occasion",       where:"Rota Reports on special occasion days" },
  { key:"sponsor",  icon:"🤝", label:"Sponsorships",            short:"Sponsorship",    where:"Temple Admin → Sponsorships" },
];
const streamOf = k => REVENUE_STREAMS.find(s => s.key === k) || REVENUE_STREAMS[1];
const streamCat = (config, k) => { const v = ((config || {}).revenueStreams || {})[k]; return v === undefined ? SERVICE_BUDGET_DEFAULT : v; };
// The special occasion on a day ("YYYY-MM-DD"), if there is one
const occasionOn = (day, specials) => (specials || []).find(sp => sp && sp.date && localDay(sp.date) === day) || null;
const STREAM_BADGE = { so:"bg-emerald-50 text-emerald-700 border-emerald-200", rota:"bg-indigo-50 text-indigo-700 border-indigo-200",
  occasion:"bg-amber-50 text-amber-800 border-amber-200", sponsor:"bg-rose-50 text-rose-700 border-rose-200", booking:"bg-violet-50 text-violet-700 border-violet-200" };

// Every bit of money in (and pooja bookings), one row each:
// { stream, kind, date "YYYY-MM-DD", donor, contact, item, amount, source, serviceId, specialKey, budgetLinks }
function revenueRows({ sponsorships = [], rotaSheets = [], hundi = [], standingOrders = [], specials = [] }) {
  const rows = [], nowYm = localDay(new Date()).slice(0, 7), nowY = parseInt(nowYm.slice(0, 4));
  const onDay = day => { const sp = occasionOn(day, specials); return sp ? { stream:"occasion", specialKey:sp.key, occasion:sp.label || sp.tag || "Occasion" } : { stream:"rota" }; };
  standingOrders.forEach(o => { const amt = soAmt(o); if (!o.from || !amt) return;
    for (let y = parseInt(o.from.slice(0, 4)); y <= nowY; y++) { const n = soMonths(o, y, nowYm);
      if (n) rows.push({ stream:"so", kind:"so", date:(o.from > y + "-01" ? o.from : y + "-01") + "-01", donor:o.name, contact:o.contact || "", soId:o.id,
        item:n + " month" + (n === 1 ? "" : "s") + " × " + gbpRate(amt), amount:n * amt, source:"Standing order" }); } });
  rotaSheets.filter(sh => sh.status === "closed" && sh.date).forEach(sh => { const day = localDay(sh.date), on = onDay(day);
    const at = parseFloat((sh.archanaTickets || {}).amount || 0);
    if (at) rows.push({ ...on, kind:"archana", date:day, donor:"", item:"Archana", amount:at, source:"Rota Report" });
    ((sh.donationBook || {}).donors || []).forEach(dn => { const a = parseFloat(dn.amount) || 0; if (!a) return;
      rows.push({ ...on, kind:dn.serviceId ? "service" : "donation", date:dn.date || day, donor:(dn.name || "").trim(), contact:dn.contact || "",
        item:dn.serviceId ? (dn.purpose || "Service") : "Donation" + (dn.purpose && dn.purpose !== "General" ? " · " + dn.purpose : ""), amount:a, source:"Rota Report", serviceId:dn.serviceId || "" }); });
    const oh = parseFloat((sh.hundi || {}).amount || 0);
    if (oh) rows.push({ ...on, kind:"hundi", date:day, donor:"", item:"Hundi", amount:oh, source:"Hundi" }); });
  hundi.forEach(h => { const a = parseFloat(h.amount) || 0; if (!a || !h.date) return; const day = String(h.date).slice(0, 10);
    rows.push({ ...onDay(day), kind:"hundi", date:day, donor:"", item:"Hundi", amount:a, source:"Hundi" }); });
  sponsorships.forEach(ar => (ar.donations || []).forEach(d => { const dates = (d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).slice().sort();
    const date = dates[0] || d.startDate || ""; if (!date) return;
    if (d.bookingId) return rows.push({ stream:"rota", kind:"booking", date, donor:(d.donor || "").trim(), contact:d.contact || "", item:"Pooja booking · " + ar.name, amount:0, source:"Pooja booking" });
    rows.push({ stream:"sponsor", kind:"sponsor", date, donor:(d.donor || "").trim(), contact:d.contact || "", item:ar.name + (dates.length > 1 ? " · " + dates.length + " days" : ""),
      amount:parseFloat(d.amount) || 0, source:"Sponsorship", budgetLinks:d.budgetLinks || [] }); }));
  return rows;
}

// Matching a name or phone/email in a record to a donor (their name, an earlier spelling, or contact)
const contactKey = c => { const s = String(c || "").trim().toLowerCase(); if (s.includes("@")) return s; const d = s.replace(/\D/g, ""); return d.length >= 10 ? d.slice(-10) : ""; };
function donorIndex(donors) {
  const byName = {}, byContact = {};
  (donors || []).forEach(d => { [d.name].concat(d.aka || []).forEach(n => { const k = donorKeyOf(n); if (k && !byName[k]) byName[k] = d; });
    [d.contact, d.email].forEach(c => { const k = contactKey(c); if (k && !byContact[k]) byContact[k] = d; }); });
  return (name, contact) => byName[donorKeyOf(name)] || byContact[contactKey(contact)] || null;
}

// Finance → which budget line each stream counts towards
function RevenueStreamsPanel({ config = {}, upConfig, rows = [], budgets = [], showToast }) {
  const thisYear = new Date().getFullYear();
  const [year, setYear] = useState(thisYear);
  const years = [...new Set([thisYear - 1, thisYear, thisYear + 1].concat(rows.map(r => parseInt(r.date.slice(0, 4))).filter(Boolean)))].sort();
  const inYear = rows.filter(r => r.date.slice(0, 4) === String(year) && r.amount > 0);
  const total = inYear.reduce((t, r) => t + r.amount, 0);
  const yb = budgets.find(b => b.kind === "yearly" && b.year === year);
  const cats = [...new Set(BUDGET_LINE_KINDS.map(k => k.cat).concat(((yb || {}).lines || []).map(l => l.cat)))];
  const setCat = (k, v) => { if (!upConfig) return; upConfig({ ...config, revenueStreams: { ...(config.revenueStreams || {}), [k]: v } }); showToast && showToast(streamOf(k).label + " → " + (v || "not counted")); };
  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">
      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-lg">💰</span>
        <div className="flex-1 min-w-[12rem]">
          <div className="font-bold text-slate-800 text-sm">Revenue streams · {gbp0(total)} in {year}</div>
          <div className="text-xs text-slate-500">Where the money comes from, and the line of the {year} yearly budget it counts towards.</div>
        </div>
        <select value={year} onChange={e => setYear(parseInt(e.target.value))} className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white">{years.map(y => <option key={y} value={y}>{y}</option>)}</select>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
        {REVENUE_STREAMS.map(s => { const rs = inYear.filter(r => r.stream === s.key), amt = rs.reduce((t, r) => t + r.amount, 0);
          const people = new Set(rs.filter(r => r.donor).map(r => donorKeyOf(r.donor))).size, cat = streamCat(config, s.key);
          const missing = cat && yb && !(yb.lines || []).some(l => l.cat === cat);
          return (
            <div key={s.key} className="border border-slate-200 rounded-xl p-3 space-y-1.5">
              <div className="text-xs font-bold text-slate-600">{s.icon} {s.label}</div>
              <div className="text-xl font-black text-slate-800">{gbp0(amt)}</div>
              <div className="text-[11px] text-slate-500">{total ? Math.round(amt * 100 / total) + "% · " : ""}{people} donor{people === 1 ? "" : "s"}</div>
              <label className="block text-[11px] font-semibold text-slate-500">Counts towards
                <select value={cat} onChange={e => setCat(s.key, e.target.value)} disabled={!upConfig} className="mt-0.5 w-full border border-slate-200 rounded-lg px-2 py-1 text-xs bg-white">
                  {cats.map(c => <option key={c} value={c}>{c}</option>)}<option value="">Not counted</option></select></label>
              {missing && <div className="text-[11px] text-amber-700">The {year} budget has no "{cat}" line, so it counts to the budget total only.</div>}
              {!yb && cat && <div className="text-[11px] text-amber-700">No {year} yearly budget yet.</div>}
              <div className="text-[10px] text-slate-400">{s.key === "occasion" ? "An occasion with its own budget counts there first. " : s.key === "sponsor" ? "A sponsorship linked to a budget on its form counts there. " : ""}From: {s.where}</div>
            </div>); })}
      </div>
    </div>
  );
}

// Members are donors too: the donor list with every approved member in it, no duplicates.
// A donor matching a member (by name, then by phone or email) takes the member's name.
function memberSync(donors, members) {
  const ok = (members || []).filter(m => (m.name || "").trim() && m.approved !== false && m.approved !== "rejected")
    .filter((m, i, a) => a.findIndex(x => donorKeyOf(x.name) === donorKeyOf(m.name)) === i);   // one per name
  let list = [], renames = [], claimed = new Set(), added = 0, merged = 0, touched = 0;
  const addedNames = [], merges = [], filled = [];
  // donors already saved under the same name (or one's earlier spelling) become one
  (donors || []).forEach(d => { const same = list.find(x => [x.name].concat(x.aka || []).some(n => [d.name].concat(d.aka || []).some(m => donorKeyOf(m) === donorKeyOf(n))));
    if (!same) return list.push(d);
    const rec = { ...same }; Object.keys(d).forEach(k => { const v = rec[k]; if (v === undefined || v === "" || (Array.isArray(v) && !v.length)) rec[k] = d[k]; });
    rec.aka = [...new Set((same.aka || []).concat(d.aka || [], d.name !== same.name ? [d.name] : []))].filter(n => donorKeyOf(n) !== donorKeyOf(same.name)); if (!rec.aka.length) delete rec.aka;
    if (d.name !== same.name && donorKeyOf(d.name) !== donorKeyOf(same.name)) renames.push({ from: d.name, to: same.name });
    list = list.map(x => x === same ? rec : x); merged++; touched++; merges.push({ from: d.name, to: same.name }); });
  const byName = (d, n) => [d.name].concat(d.aka || []).some(x => donorKeyOf(x) === donorKeyOf(n));
  const byContact = (d, m) => (contactKey(m.phone) && contactKey(d.contact) === contactKey(m.phone)) || (contactKey(m.email) && contactKey(d.email) === contactKey(m.email));
  const hits = {};
  const full = m => { const f = (m.fullName || "").trim(); return f && donorKeyOf(f) !== donorKeyOf(m.name) ? f : ""; };
  ok.forEach(m => { hits[m.id] = list.filter(d => byName(d, m.name) || (full(m) && byName(d, full(m)))); hits[m.id].forEach(d => claimed.add(d)); });
  ok.forEach(m => { if (!hits[m.id].length) { hits[m.id] = list.filter(d => !claimed.has(d) && byContact(d, m)); hits[m.id].forEach(d => claimed.add(d)); } });
  ok.forEach(m => { const name = m.name.trim(), hit = hits[m.id];
    if (!hit.length && list.some(d => donorKeyOf(d.name) === donorKeyOf(name))) return;   // two members of the same name: one donor
    if (!hit.length) { list.push({ id: uid(), name, ...(full(m) ? { aka: [full(m)] } : {}), ...(m.phone ? { contact: m.phone.trim() } : {}), ...(m.email ? { email: m.email.trim() } : {}) }); added++; addedNames.push(name); return; }
    const [keep, ...rest] = hit;
    if (!rest.length && keep.name === name && (keep.contact || !m.phone) && (keep.email || !m.email) && (!full(m) || byName(keep, full(m)))) return;
    const rec = { ...keep }; touched++;
    rest.forEach(r => Object.keys(r).forEach(k => { const v = rec[k]; if (v === undefined || v === "" || (Array.isArray(v) && !v.length)) rec[k] = r[k]; }));
    hit.forEach(d => { if (d.name !== name && !(full(m) && donorKeyOf(d.name) === donorKeyOf(full(m)))) renames.push({ from: d.name, to: name }); });
    rec.aka = [...new Set(hit.flatMap(d => [d.name].concat(d.aka || [])).concat(full(m) ? [full(m)] : []))].filter(n => donorKeyOf(n) !== donorKeyOf(name));
    if (!rec.aka.length) delete rec.aka;
    rec.name = name; if (!rec.contact && m.phone) rec.contact = m.phone.trim(); if (!rec.email && m.email) rec.email = m.email.trim();
    rest.forEach(r => merges.push({ from: r.name, to: name }));
    if (!rest.length && keep.name === name) filled.push(name);
    list = list.filter(d => !rest.includes(d)).map(d => d === keep ? rec : d); merged += rest.length; });
  return { donors: list.sort((a, b) => a.name.localeCompare(b.name)), renames, added, merged, addedNames, merges, filled, changed: added + touched > 0 };
}

// Temple Admin → 🧾 Donors: a plain list with ticks for standing orders and sponsorships;
// tap a donor to edit or delete them
function MDDonors({ donors = [], upDonors, sponsorships = [], upSponsorships, standingOrders = [], upStandingOrders, showToast, members = [] }) {
  const [q, setQ] = useState("");
  const [filter, setFilter] = useState("");
  const [form, setForm] = useState(null);         // the donor being edited, or a new one (no id)
  const [delId, setDelId] = useState(false);
  const [showLoose, setShowLoose] = useState(false);
  const [donorsOpen, setDonorsOpen] = useState(false);
  const [syncWho, setSyncWho] = useState(false);
  const blank = { name:"", contact:"", email:"", giftAid:false, gaHouse:"", gaPostcode:"", gothram:"", nakshatram:"", family:[], notes:"" };
  const today = localDay(new Date()), nowYm = today.slice(0, 7);
  const find = donorIndex(donors);
  const okMembers = members.filter(m => (m.name || "").trim() && m.approved !== false && m.approved !== "rejected");
  const memberIx = donorIndex(okMembers.map(m => ({ ...m, contact: m.phone })));
  const memberFor = d => okMembers.find(m => donorKeyOf(m.name) === donorKeyOf(d.name)) || null;
  const isMember = d => !!memberFor(d);
  const tagOf = d => { const m = memberFor(d); if (!m) return { t: "Donor", c: "bg-slate-100 text-slate-600 border-slate-200" };
    if (m.isAdmin) return { t: "Admin", c: "bg-purple-50 text-purple-700 border-purple-200" };
    return m.role === "primary" ? { t: "Rota Lead", c: "bg-indigo-50 text-indigo-700 border-indigo-200" }
      : m.role === "secondary" ? { t: "Secondary", c: "bg-sky-50 text-sky-700 border-sky-200" } : { t: "Volunteer", c: "bg-teal-50 text-teal-700 border-teal-200" }; };
  const sync = memberSync(donors, members);
  const pendingMembers = okMembers.filter(m => !donors.some(d => donorKeyOf(d.name) === donorKeyOf(m.name))).length;
  const applySync = () => {
    upDonors(sync.donors);
    const to = {}; sync.renames.forEach(r => { to[donorKeyOf(r.from)] = r.to; });
    const ren = n => to[donorKeyOf(n)];
    if (upSponsorships && sponsorships.some(a => (a.donations || []).some(d => ren(d.donor))))
      upSponsorships(sponsorships.map(a => ({ ...a, donations: (a.donations || []).map(d => ren(d.donor) ? { ...d, donor: ren(d.donor) } : d) })));
    if (upStandingOrders && standingOrders.some(o => ren(o.name))) upStandingOrders(standingOrders.map(o => ren(o.name) ? { ...o, name: ren(o.name) } : o));
    showToast([sync.added ? sync.added + " member" + (sync.added === 1 ? "" : "s") + " added" : "", sync.renames.length ? sync.renames.length + " renamed to their member name" : "",
      sync.merged ? sync.merged + " duplicate" + (sync.merged === 1 ? "" : "s") + " merged" : ""].filter(Boolean).join(" · ") || "Donor list up to date");
  };
  // the app header stays at the top; the list headings sit just under it
  const [top, setTop] = useState(0);
  useEffect(() => { const f = () => { const h = document.querySelector("header"); setTop(h && getComputedStyle(h).position === "sticky" ? h.offsetHeight : 0); };
    f(); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, []);
  // Standing orders and sponsorships (pooja bookings included), by donor
  const so = {}, sp = {}, loose = {};
  const keyOf = d => d.id || d.name;
  const note = (map, name, contact, entry) => { const d = find(name, contact);
    if (d) (map[keyOf(d)] = map[keyOf(d)] || []).push(entry);
    else if ((name || "").trim()) { const k = donorKeyOf(name); const l = loose[k] = loose[k] || { name: name.trim(), contact: "", what: new Set() };
      l.what.add(map === so ? "Standing order" : "Sponsorship"); if (!l.contact && contact) l.contact = contact; } };
  standingOrders.forEach(o => note(so, o.name, o.contact, { id: o.id, name: o.name, text: (soAmt(o) ? gbpRate(soAmt(o)) + " a month" : "Amount not set") + (o.from ? " · from " + o.from : "") + (o.until ? " until " + o.until : ""),
    on: soActive(o, nowYm) || (!soAmt(o) && !o.until) }));
  sponsorships.forEach(a => (a.donations || []).forEach(d => { const dates = (d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).slice().sort();
    const last = dates[dates.length - 1] || d.endDate || d.startDate || "";
    note(sp, d.donor, d.contact, { text: (d.bookingId ? "Pooja booking · " : "") + a.name + (dates.length ? " · " + shortDay(dates[0]) + (dates.length > 1 ? " – " + shortDay(last) : "") : "")
      + (parseFloat(d.amount) ? " · " + gbpRate(parseFloat(d.amount)) : ""), on: !last || last >= today }); }));
  const tick = list => !list ? null : list.some(x => x.on) ? "now" : "past";
  const list = donors.filter(d => (!q || [d.name, (d.aka || []).join(" "), d.contact, d.email].join(" ").toLowerCase().includes(q.toLowerCase()))
      && (!filter || (filter === "member" ? isMember(d) : filter === "donor" ? !isMember(d) : filter === "so" ? so[keyOf(d)] : filter === "sp" ? sp[keyOf(d)] : filter === "both" ? so[keyOf(d)] && sp[keyOf(d)] : !so[keyOf(d)] && !sp[keyOf(d)])))
    .slice().sort((a, b) => a.name.localeCompare(b.name));
  const showing = donorsOpen || !!q.trim() || !!filter;
  // a search that finds one donor opens them, ready to edit
  const only = q.trim() && list.length === 1 ? list[0] : null;
  useEffect(() => { if (only && only.id && !(form && form.id === only.id)) { setForm({ ...blank, ...only, family: only.family || [] }); setDelId(false); } }, [only && only.id]);
  const looseList = Object.values(loose).sort((a, b) => a.name.localeCompare(b.name));
  const nSo = donors.filter(d => so[keyOf(d)]).length, nSp = donors.filter(d => sp[keyOf(d)]).length, nMem = donors.filter(isMember).length;
  const ic = "w-full border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const lbl = "text-xs font-semibold text-slate-600 flex flex-col gap-1";
  const open = d => { if (form && form.id && form.id === d.id) return setForm(null); setForm({ ...blank, ...d, family: d.family || [] }); setDelId(false); };
  const save = () => {
    const name = (form.name || "").trim();
    if (!name) return showToast("Enter the donor's name", "error");
    if (donors.some(d => d.id !== form.id && [d.name].concat(d.aka || []).some(n => donorKeyOf(n) === donorKeyOf(name)))) return showToast(name + " is already a donor", "error");
    if (form.giftAid && (!(form.gaHouse || "").trim() || !(form.gaPostcode || "").trim())) return showToast("Gift Aid needs the house name or number and postcode", "error");
    const old = donors.find(d => d.id === form.id);
    const aka = [...new Set((form.aka || []).concat(old && donorKeyOf(old.name) !== donorKeyOf(name) ? [old.name] : []))].filter(n => donorKeyOf(n) !== donorKeyOf(name));
    const rec = { ...(old || {}), id: form.id || uid(), name, contact: (form.contact || "").trim(), email: (form.email || "").trim(),
      giftAid: !!form.giftAid, gaHouse: form.giftAid ? (form.gaHouse || "").trim() : "", gaPostcode: form.giftAid ? (form.gaPostcode || "").trim().toUpperCase() : "",
      gothram: (form.gothram || "").trim(), nakshatram: (form.nakshatram || "").trim(), family: cleanFamily(form.family), notes: (form.notes || "").trim(), aka };
    Object.keys(rec).forEach(k => { if (rec[k] === "" || rec[k] === false || (Array.isArray(rec[k]) && !rec[k].length)) delete rec[k]; });
    upDonors((old ? donors.map(d => d.id === old.id ? rec : d) : [...donors, rec]).sort((a, b) => a.name.localeCompare(b.name)));
    // a corrected name is corrected on their standing orders and sponsorships too
    if (old && old.name !== name) {
      const same = n => donorKeyOf(n) === donorKeyOf(old.name);
      if (upSponsorships && sponsorships.some(a => (a.donations || []).some(d => same(d.donor))))
        upSponsorships(sponsorships.map(a => ({ ...a, donations: (a.donations || []).map(d => same(d.donor) ? { ...d, donor: name } : d) })));
      if (upStandingOrders && standingOrders.some(o => same(o.name))) upStandingOrders(standingOrders.map(o => same(o.name) ? { ...o, name } : o));
    }
    setForm(null); showToast(old ? "Donor updated" : "Donor added");
  };
  const remove = () => { upDonors(donors.filter(x => x.id !== form.id)); showToast(form.name + " deleted"); setForm(null); setDelId(false); };
  // the standing order / sponsorship name is the same person as an existing donor: keep it as their other name
  // attach a standing order to the donor being edited; a separate donor entry under its name is merged in
  const addSo = oid => { const o = standingOrders.find(x => x.id === oid), me = donors.find(x => x.id === form.id); if (!o || !me) return;
    const same = n => donorKeyOf(n) === donorKeyOf(o.name);
    const other = donors.find(d => d.id !== me.id && [d.name].concat(d.aka || []).some(same));
    if (other && isMember(other)) return showToast(o.name + " is the member " + other.name + " — open them instead", "error");
    const rec = { ...me };
    if (other) Object.keys(other).forEach(k => { const v = rec[k]; if (v === undefined || v === "" || (Array.isArray(v) && !v.length)) rec[k] = other[k]; });
    rec.aka = [...new Set((me.aka || []).concat(o.name, other ? [other.name].concat(other.aka || []) : []))].filter(n => donorKeyOf(n) !== donorKeyOf(me.name));
    if (!rec.aka.length) delete rec.aka;
    upDonors(donors.filter(d => !other || d.id !== other.id).map(d => d.id === me.id ? rec : d));
    setForm(f => ({ ...f, aka: rec.aka || [] }));
    showToast("Standing order " + o.name + " added to " + me.name + (other ? " · separate entry removed" : "")); };
  const unlinkSo = name => { const me = donors.find(x => x.id === form.id); if (!me) return;
    const aka = (me.aka || []).filter(n => donorKeyOf(n) !== donorKeyOf(name));
    upDonors(donors.map(d => d.id === me.id ? { ...d, aka } : d)); setForm(f => ({ ...f, aka })); showToast(name + " unlinked from " + me.name); };
  const linkLoose = (l, id) => { const d = donors.find(x => x.id === id); if (!d) return;
    upDonors(donors.map(x => x === d ? { ...x, aka: [...new Set((x.aka || []).concat(l.name))] } : x)); showToast(l.name + " linked to " + d.name); };
  const addLoose = ls => { const add = ls.filter(l => !find(l.name, l.contact)).map(l => { const c = (l.contact || "").trim();
      return { id: uid(), name: l.name, ...(c ? (c.includes("@") ? { email: c } : { contact: c }) : {}) }; });
    if (!add.length) return; upDonors([...donors, ...add].sort((a, b) => a.name.localeCompare(b.name))); showToast(add.length === 1 ? add[0].name + " added" : add.length + " donors added"); };
  const Tick = ({ t }) => t === "now" ? <span className="text-emerald-600 font-black text-base">✓</span> : t === "past" ? <span className="text-slate-300 font-black text-base" title="Ended">✓</span> : <span className="text-slate-200">–</span>;

  const editor = (
    <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 space-y-3 my-1">
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
        <label className={lbl}>Name *<input value={form ? form.name : ""} onChange={e => setForm({ ...form, name: e.target.value })} className={ic + " disabled:bg-slate-100 disabled:text-slate-500"} autoFocus={form && !form.id}
          disabled={!!(form && form.id && memberFor(donors.find(d => d.id === form.id) || form))}/>
          {form && form.id && memberFor(donors.find(d => d.id === form.id) || form) && <span className="font-normal text-[10px] text-slate-400">Member's name — change it in Members</span>}</label>
        <label className={lbl}>Phone<input value={(form && form.contact) || ""} onChange={e => setForm({ ...form, contact: e.target.value })} inputMode="tel" className={ic}/></label>
        <label className={lbl}>Email<input value={(form && form.email) || ""} onChange={e => setForm({ ...form, email: e.target.value })} inputMode="email" className={ic}/></label>
      </div>
      {form && <>
        <label className="flex items-start gap-2 text-xs text-slate-700"><input type="checkbox" checked={!!form.giftAid} onChange={e => setForm({ ...form, giftAid: e.target.checked })} className="mt-0.5"/>
          <span><b>Gift Aid</b> — UK taxpayer, agreed the temple may claim Gift Aid</span></label>
        {form.giftAid && <div className="grid grid-cols-2 gap-2">
          <label className={lbl}>House name or number<input value={form.gaHouse || ""} onChange={e => setForm({ ...form, gaHouse: e.target.value })} className={ic}/></label>
          <label className={lbl}>Postcode<input value={form.gaPostcode || ""} onChange={e => setForm({ ...form, gaPostcode: e.target.value })} className={ic}/></label></div>}
        <div className="grid grid-cols-2 gap-2">
          <label className={lbl}>Gothram<input value={form.gothram || ""} onChange={e => setForm({ ...form, gothram: e.target.value })} className={ic}/></label>
          <label className={lbl}>Nakshatram<input value={form.nakshatram || ""} onChange={e => setForm({ ...form, nakshatram: e.target.value })} className={ic}/></label>
        </div>
        <div className="space-y-1"><div className="text-xs font-semibold text-slate-600">Family (for the Sankalpam)</div>
          <FamilyRows family={form.family || []} onChange={f => setForm({ ...form, family: f })} ic={ic}/></div>
        <label className={lbl}>Notes<input value={form.notes || ""} onChange={e => setForm({ ...form, notes: e.target.value })} className={ic}/></label>
        {form.id && (so[keyOf(form)] || sp[keyOf(form)]) && (
          <div className="text-xs text-slate-600 space-y-0.5">
            {(so[keyOf(form)] || []).map((x, i) => <div key={"o" + i} className={"flex items-center gap-1 " + (x.on ? "" : "text-slate-400")}>
              <span className="flex-1 min-w-0">🏦 Standing order{donorKeyOf(x.name) !== donorKeyOf(form.name) ? " (" + x.name + ")" : ""} · {x.text}</span>
              {donorKeyOf(x.name) !== donorKeyOf(form.name) && <button onClick={() => unlinkSo(x.name)} className="text-red-400 hover:text-red-600 px-1" title="Not this donor's standing order">✕</button>}</div>)}
            {(sp[keyOf(form)] || []).map((x, i) => <div key={"s" + i} className={x.on ? "" : "text-slate-400"}>🤝 {x.text}</div>)}
          </div>)}
        {form.id && !String(form.id).startsWith("m:") && standingOrders.length > 0 && (
          <select value="" onChange={e => addSo(e.target.value)} className="w-full border border-emerald-200 rounded-lg px-2 py-1.5 text-xs bg-white text-emerald-800 font-semibold">
            <option value="">＋ Add a standing order to {form.name}…</option>
            {standingOrders.filter(o => !(so[keyOf(form)] || []).some(x => x.id === o.id)).slice().sort((a, b) => a.name.localeCompare(b.name))
              .map(o => <option key={o.id} value={o.id}>{o.name}{soAmt(o) ? " · " + gbpRate(soAmt(o)) + " a month" : ""}{find(o.name, o.contact) ? " (now on " + find(o.name, o.contact).name + ")" : ""}</option>)}
          </select>)}
        {delId ? (
          <div className="bg-red-50 border border-red-200 rounded-lg p-2.5 space-y-2">
            <div className="text-xs text-red-800"><b>Delete {form.name}?</b> Their phone, email, Gift Aid and Sankalpam details are removed.
              {(so[keyOf(form)] || sp[keyOf(form)]) ? " Their standing orders and sponsorships stay, under their name." : ""}</div>
            <div className="flex gap-2"><button onClick={remove} className="text-xs font-bold bg-red-600 hover:bg-red-700 text-white px-3 py-2 rounded-lg">Yes, delete</button>
              <button onClick={() => setDelId(false)} className="text-xs text-slate-600 px-3 py-2">Keep</button></div>
          </div>
        ) : (
          <div className="flex gap-2 items-center">
            <button onClick={save} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-xs font-bold">{form.id ? "Save" : "Add donor"}</button>
            <button onClick={() => setForm(null)} className="text-xs text-slate-500 px-2">Cancel</button>
            <span className="flex-1"/>
            {form.id && <button onClick={() => setDelId(true)} className="text-xs font-bold text-red-600 border border-red-200 bg-white hover:bg-red-50 px-3 py-2 rounded-lg">🗑 Delete</button>}
          </div>)}
      </>}
    </div>);

  return (
    <div className="space-y-3">
      {sync.changed && (
        <div className="bg-sky-50 border border-sky-200 rounded-2xl p-3 flex items-center gap-2 flex-wrap">
          <div className="flex-1 min-w-[12rem] text-xs text-sky-900"><b>👥 Members are donors too.</b> {sync.added ? sync.added + " member" + (sync.added === 1 ? " isn't" : "s aren't") + " in the donor list yet. " : ""}
            {sync.renames.length ? sync.renames.length + " donor" + (sync.renames.length === 1 ? "" : "s") + " will take their member name (" + sync.renames.slice(0, 3).map(r => r.from + " → " + r.to).join(", ") + (sync.renames.length > 3 ? "…" : "") + "). " : ""}
            {sync.merged ? sync.merged + " duplicate" + (sync.merged === 1 ? "" : "s") + " will be merged. " : ""}{sync.filled.length ? sync.filled.length + " donor" + (sync.filled.length === 1 ? " gets" : "s get") + " details from their member record. " : ""}No one is added twice.</div>
          <button onClick={() => setSyncWho(!syncWho)} className="text-xs font-bold text-sky-700 px-2 py-2">{syncWho ? "Hide ▲" : "See who ▼"}</button>
          <button onClick={applySync} className="bg-sky-600 hover:bg-sky-700 text-white px-3 py-2 rounded-xl text-xs font-bold">Add members</button>
          {syncWho && (
            <div className="w-full bg-white border border-sky-100 rounded-xl p-2.5 text-xs text-slate-700 space-y-1.5">
              {sync.addedNames.length > 0 && <div><b className="text-sky-800">➕ Added to the donor list:</b> {sync.addedNames.join(", ")}</div>}
              {sync.renames.length > 0 && <div><b className="text-sky-800">✏️ Take their member name:</b> {sync.renames.map(r => r.from + " → " + r.to).join(", ")}</div>}
              {sync.merges.length > 0 && <div><b className="text-sky-800">🔗 Merged (same person):</b> {sync.merges.map(r => r.from + " into " + r.to).join(", ")}</div>}
              {sync.filled.length > 0 && <div><b className="text-sky-800">📇 Phone, email or full name filled in from Members:</b> {sync.filled.join(", ")}</div>}
            </div>)}
        </div>)}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm px-3 pb-3 sm:px-4 sm:pb-4">
        <div className="sticky z-20 bg-white pt-3 sm:pt-4 space-y-2" style={{ top }}>
        <div className="flex items-center gap-2 flex-wrap">
          <h2 className="font-bold text-slate-800 flex-1">🧾 Donors <span className="text-xs font-normal text-slate-500">· {donors.length} · {nMem} members · {nSo} on standing orders · {nSp} sponsoring</span></h2>
          {!(form && !form.id) && <button onClick={() => { setForm(blank); setDelId(false); }} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ Add donor</button>}
        </div>
        <div className="flex gap-2">
          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search a donor…" type="search" className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white flex-1 min-w-0"/>
          <select value={filter} onChange={e => setFilter(e.target.value)} className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white">
            <option value="">All</option><option value="member">Members</option><option value="donor">Donors only (not members)</option><option value="so">Standing order</option><option value="sp">Sponsorship</option><option value="both">Both</option><option value="none">Neither</option></select>
        </div>
          <button onClick={() => { setDonorsOpen(!donorsOpen); if (donorsOpen) { setQ(""); setFilter(""); } }}
            className={"w-full text-xs font-bold px-3 py-2 rounded-lg " + (showing ? "bg-slate-100 text-slate-600" : "bg-indigo-50 text-indigo-700 border border-indigo-200")}>
            {showing ? (q.trim() || filter ? list.length + " found · Hide all ▲" : "Hide list ▲") : "Show all " + donors.length + " donors ▼"}</button>
          {showing && <div className="grid grid-cols-[1fr,4.5rem,4.5rem] items-end text-[10px] font-bold uppercase tracking-wide text-slate-500 border-b border-slate-200 pb-1.5 px-1">
            <span>Donor</span><span className="text-center leading-tight">Standing order</span><span className="text-center">Sponsor</span></div>}
        </div>
        {form && !form.id && <div className="pt-2">{editor}</div>}
        {showing && <div>
          {list.length === 0 ? <p className="text-sm text-slate-400 py-4 text-center">No donors to show.</p> : list.map(d => { const isOpen = form && form.id && form.id === d.id;
            return (
              <div key={keyOf(d)} className="border-b border-slate-100">
                <button onClick={() => open(d)} className={"w-full grid grid-cols-[1fr,4.5rem,4.5rem] items-center text-left py-2 px-1 rounded-lg " + (isOpen ? "bg-indigo-50" : "hover:bg-slate-50")}>
                  <span className="min-w-0"><span className="block text-sm font-semibold text-slate-800 break-words">{d.name}{isMember(d) && <span className={"ml-1.5 align-middle whitespace-nowrap text-[10px] font-bold px-1.5 py-px rounded border " + tagOf(d).c}>{tagOf(d).t}</span>}</span>
                    {(d.contact || d.email) && <span className="block text-[11px] text-slate-400 truncate">{d.contact || d.email}</span>}</span>
                  <span className="text-center"><Tick t={tick(so[keyOf(d)])}/></span>
                  <span className="text-center"><Tick t={tick(sp[keyOf(d)])}/></span>
                </button>
                {isOpen && editor}
              </div>); })}
          <div className="text-[10px] text-slate-400 pt-2 px-1"><span className="text-emerald-600 font-bold">✓</span> current · <span className="text-slate-300 font-bold">✓</span> ended · tap a donor to edit or delete</div>
        </div>}
      </div>

      {looseList.length > 0 && (
        <div className="bg-white rounded-2xl border border-amber-200 shadow-sm">
          <button onClick={() => setShowLoose(!showLoose)} className="w-full flex items-center gap-2 p-3 text-left">
            <span className="flex-1 text-sm font-bold text-slate-800">⚠️ {looseList.length} name{looseList.length === 1 ? "" : "s"} on standing orders or sponsorships not matched to a donor</span>
            <span className="text-xs font-bold text-amber-800">{showLoose ? "Hide ▲" : "Show ▼"}</span>
          </button>
          {showLoose && <div className="px-3 pb-3 space-y-2">
            <p className="text-xs text-slate-500">For each name: if it's someone already in the list (often a member's full bank name), choose them under <b>Same person as…</b> — the name is kept so their standing order ticks against them. If it's someone new, tap <b>+ Add</b>.</p>
            <button onClick={() => addLoose(looseList)} className="bg-amber-600 hover:bg-amber-700 text-white px-3 py-1.5 rounded-lg text-xs font-bold">+ Add all {looseList.length}</button>
            {looseList.map(l => (
              <div key={l.name} className="py-1 flex items-center gap-2 border-b border-slate-50">
                <span className="flex-1 min-w-0 text-sm text-slate-800 break-words">{l.name} <span className="text-[11px] text-slate-400">· {[...l.what].join(", ")}</span></span>
                <select value="" onChange={e => linkLoose(l, e.target.value)} className="border border-slate-200 rounded-lg px-1.5 py-1 text-xs bg-white max-w-[9rem]">
                  <option value="">Same person as…</option>{donors.filter(d => d.id).slice().sort((a, b) => a.name.localeCompare(b.name)).map(d => <option key={d.id} value={d.id}>{d.name}</option>)}</select>
                <button onClick={() => addLoose([l])} className="text-xs font-bold text-indigo-600 px-2 whitespace-nowrap">+ Add</button>
              </div>))}
          </div>}
        </div>)}
    </div>
  );
}
