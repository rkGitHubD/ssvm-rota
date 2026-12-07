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

// Temple Admin → 🧾 Donors: everyone who gives, with what they give in each stream
function MDDonors({ donors = [], upDonors, sponsorships = [], upSponsorships, standingOrders = [], upStandingOrders, rotaSheets = [], hundi = [], specials = [], config = {}, showToast }) {
  const thisYear = new Date().getFullYear();
  const [year, setYear] = useState(thisYear);
  const [q, setQ] = useState("");
  const [stream, setStream] = useState("");
  const [form, setForm] = useState(null);
  const [delId, setDelId] = useState(false);
  const [showLoose, setShowLoose] = useState(false);
  const rows = revenueRows({ sponsorships, rotaSheets, hundi, standingOrders, specials });
  const find = donorIndex(donors);
  const by = {}, loose = {};
  rows.filter(r => r.donor).forEach(r => { const d = find(r.donor, r.contact);
    if (d) (by[d.id || d.name] = by[d.id || d.name] || []).push(r);
    else { const k = donorKeyOf(r.donor); const l = loose[k] = loose[k] || { name:r.donor, contact:"", rows:[] }; l.rows.push(r); if (!l.contact && r.contact) l.contact = r.contact; } });
  const rowsOf = d => by[d.id || d.name] || [];
  const yr = rs => rs.filter(r => r.date.slice(0, 4) === String(year));
  const sum = rs => rs.reduce((t, r) => t + r.amount, 0);
  const streamsOf = rs => [...new Set(rs.map(r => r.kind === "booking" ? "booking" : r.stream))];
  const badge = k => k === "booking" ? { icon:"🪔", short:"Pooja booking" } : streamOf(k);
  const hasSk = d => d.gothram || d.nakshatram || cleanFamily(d.family).length;
  const list = donors.filter(d => (!q || [d.name, (d.aka || []).join(" "), d.contact, d.email, d.gothram].join(" ").toLowerCase().includes(q.toLowerCase()))
      && (!stream || (stream === "none" ? !rowsOf(d).length : streamsOf(rowsOf(d)).includes(stream))))
    .slice().sort((a, b) => sum(yr(rowsOf(b))) - sum(yr(rowsOf(a))) || a.name.localeCompare(b.name));
  const looseList = Object.values(loose).sort((a, b) => sum(b.rows) - sum(a.rows));
  const ic = "w-full border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const lbl = "text-xs font-semibold text-slate-600 flex flex-col gap-1";
  const onOrders = name => standingOrders.filter(o => donorKeyOf(o.name) === donorKeyOf(name)).length
    + sponsorships.reduce((t, a) => t + (a.donations || []).filter(d => donorKeyOf(d.donor) === donorKeyOf(name)).length, 0);

  const blank = { name:"", contact:"", email:"", giftAid:false, gaHouse:"", gaPostcode:"", gothram:"", nakshatram:"", family:[], notes:"" };
  const open = (d, del) => { setForm({ ...blank, ...d, family: d.family || [] }); setDelId(!!del); window.scrollTo && window.scrollTo({ top: 0, behavior: "smooth" }); };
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
  const addLoose = ls => { const add = ls.filter(l => !find(l.name, l.contact)).map(l => { const c = (l.contact || "").trim();
      return { id: uid(), name: l.name.trim(), ...(c ? (c.includes("@") ? { email: c } : { contact: c }) : {}) }; });
    if (!add.length) return; upDonors([...donors, ...add].sort((a, b) => a.name.localeCompare(b.name))); showToast(add.length === 1 ? add[0].name + " added" : add.length + " donors added"); };
  const formRows = form && form.id ? rowsOf(donors.find(d => d.id === form.id) || form).slice().sort((a, b) => b.date.localeCompare(a.date)) : [];
  const years = [...new Set([thisYear - 1, thisYear, thisYear + 1].concat(rows.map(r => parseInt(r.date.slice(0, 4))).filter(Boolean)))].sort();

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">
        <div className="flex items-start gap-2 flex-wrap">
          <div className="flex-1 min-w-[14rem]">
            <h2 className="font-bold text-slate-800">🧾 Donors</h2>
            <p className="text-xs text-slate-500">Everyone who gives, in one place. Phone, email, Gift Aid and Sankalpam details are kept here once and used for standing orders, Rota Report donations, pooja bookings and sponsorships.</p>
          </div>
          <select value={year} onChange={e => setYear(parseInt(e.target.value))} className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white">{years.map(y => <option key={y} value={y}>{y}</option>)}</select>
        </div>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-2">
          {REVENUE_STREAMS.map(s => { const rs = yr(rows).filter(r => r.stream === s.key && r.amount > 0), n = new Set(rs.filter(r => r.donor).map(r => donorKeyOf(r.donor))).size;
            return (
              <button key={s.key} onClick={() => setStream(stream === s.key ? "" : s.key)}
                className={"text-left rounded-xl p-2.5 border transition-all " + (stream === s.key ? "border-indigo-400 bg-indigo-50 ring-2 ring-indigo-200" : "border-slate-200 bg-slate-50 hover:bg-slate-100")}>
                <div className="text-[11px] font-bold text-slate-600 truncate">{s.icon} {s.label}</div>
                <div className="text-lg font-black text-slate-800">{gbp0(sum(rs))}</div>
                <div className="text-[10px] text-slate-500">{n} donor{n === 1 ? "" : "s"} · {streamCat(config, s.key) || "not counted"}</div>
              </button>); })}
        </div>
      </div>

      {form && (
        <div className="bg-indigo-50 border border-indigo-200 rounded-2xl p-4 space-y-3">
          <div className="font-bold text-slate-800 text-sm">{form.id ? "✏️ " + form.name : "+ New donor"}</div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            <label className={lbl}>Name *<input value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} className={ic} autoFocus={!form.id}/></label>
            <label className={lbl}>Phone<input value={form.contact || ""} onChange={e => setForm({ ...form, contact: e.target.value })} inputMode="tel" className={ic}/></label>
            <label className={lbl}>Email<input value={form.email || ""} onChange={e => setForm({ ...form, email: e.target.value })} inputMode="email" className={ic}/></label>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-3 space-y-2">
            <label className="flex items-start gap-2 text-xs text-slate-700"><input type="checkbox" checked={!!form.giftAid} onChange={e => setForm({ ...form, giftAid: e.target.checked })} className="mt-0.5"/>
              <span><b>Gift Aid</b> — a UK taxpayer who has agreed the temple may claim Gift Aid on their donations</span></label>
            {form.giftAid && <div className="grid grid-cols-2 gap-2">
              <label className={lbl}>House name or number<input value={form.gaHouse || ""} onChange={e => setForm({ ...form, gaHouse: e.target.value })} className={ic}/></label>
              <label className={lbl}>Postcode<input value={form.gaPostcode || ""} onChange={e => setForm({ ...form, gaPostcode: e.target.value })} className={ic}/></label></div>}
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-3 space-y-2">
            <div className="text-xs font-bold text-slate-600">🙏 Sankalpam details</div>
            <div className="grid grid-cols-2 gap-2">
              <label className={lbl}>Gothram<input value={form.gothram || ""} onChange={e => setForm({ ...form, gothram: e.target.value })} className={ic}/></label>
              <label className={lbl}>Nakshatram<input value={form.nakshatram || ""} onChange={e => setForm({ ...form, nakshatram: e.target.value })} className={ic}/></label>
            </div>
            <div className="text-xs font-semibold text-slate-600">Family</div>
            <FamilyRows family={form.family || []} onChange={f => setForm({ ...form, family: f })} ic={ic}/>
          </div>
          <label className={lbl}>Notes<input value={form.notes || ""} onChange={e => setForm({ ...form, notes: e.target.value })} className={ic}/></label>
          {(form.aka || []).length > 0 && <div className="text-[11px] text-slate-500">Also found as: {form.aka.join(", ")}</div>}
          <div className="flex gap-2 items-center flex-wrap">
            <button onClick={save} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-xs font-bold">{form.id ? "Save changes" : "Add donor"}</button>
            <button onClick={() => setForm(null)} className="text-xs text-slate-500 px-2">Cancel</button>
            <span className="flex-1"/>
            {form.id && !delId && <button onClick={() => setDelId(true)} className="text-xs font-bold text-red-600 border border-red-200 bg-white hover:bg-red-50 px-3 py-2 rounded-lg">🗑 Delete donor</button>}
          </div>
          {form.id && delId && (
            <div className="bg-red-50 border border-red-200 rounded-xl p-3 space-y-2">
              <div className="text-sm font-bold text-red-700">Delete {form.name} from the donor list?</div>
              <div className="text-xs text-red-800">Their phone, email, Gift Aid and Sankalpam details will be removed.
                {(onOrders(form.name) || formRows.length) ? " What they have given stays in the records under their name"
                  + (onOrders(form.name) ? " (" + onOrders(form.name) + " standing order" + (onOrders(form.name) === 1 ? "" : "s") + "/sponsorship" + (onOrders(form.name) === 1 ? "" : "s") + " still running)" : "")
                  + ", and they will show under \u201cnames not in the donor list\u201d." : ""}</div>
              <div className="flex gap-2">
                <button onClick={() => { upDonors(donors.filter(x => x.id !== form.id)); setForm(null); setDelId(false); showToast(form.name + " deleted"); }} className="text-xs font-bold bg-red-600 hover:bg-red-700 text-white px-3 py-2 rounded-lg">Yes, delete</button>
                <button onClick={() => setDelId(false)} className="text-xs text-slate-600 px-3 py-2">Keep</button>
              </div>
            </div>)}
          {form.id && (
            <div className="bg-white border border-slate-200 rounded-xl p-3">
              <div className="text-xs font-bold text-slate-600 mb-2">What they give · {gbp0(sum(formRows))} in all{yr(formRows).length ? " · " + gbp0(sum(yr(formRows))) + " in " + year : ""}</div>
              {formRows.length === 0 ? <div className="text-xs text-slate-400">Nothing recorded yet.</div> : (
                <div className="space-y-1">
                  {formRows.map((r, i) => (
                    <div key={i} className="flex items-center gap-2 text-xs border-b border-slate-50 pb-1">
                      <span className="text-slate-400 w-16 flex-shrink-0">{shortDay(r.date)}</span>
                      <span className={"text-[10px] font-bold px-1.5 py-0.5 rounded-full border flex-shrink-0 " + STREAM_BADGE[r.kind === "booking" ? "booking" : r.stream]}>{badge(r.kind === "booking" ? "booking" : r.stream).short}</span>
                      <span className="flex-1 min-w-0 truncate text-slate-700">{r.item}{r.occasion ? " · " + r.occasion : ""}</span>
                      <span className="font-semibold text-slate-800">{r.amount ? gbpRate(r.amount) : "—"}</span>
                    </div>))}
                </div>)}
            </div>)}
        </div>)}

      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">
        <div className="flex items-center gap-2 flex-wrap">
          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search name, phone, email…" className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white flex-1 min-w-[10rem]"/>
          <select value={stream} onChange={e => setStream(e.target.value)} className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white">
            <option value="">All donors</option>{REVENUE_STREAMS.map(s => <option key={s.key} value={s.key}>{s.icon} {s.label}</option>)}
            <option value="booking">🪔 Pooja bookings</option><option value="none">Nothing recorded</option></select>
          {!form && <button onClick={() => open(blank)} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ Add donor</button>}
        </div>
        <div className="text-xs text-slate-500">{list.length} of {donors.length} donors{stream ? " · " + (stream === "booking" ? "Pooja bookings" : stream === "none" ? "nothing recorded" : streamOf(stream).label) : ""} · sorted by {year} giving</div>
        {list.length === 0 ? <p className="text-sm text-slate-400 py-3 text-center">No donors to show.</p> : (
          <div className="divide-y divide-slate-100">
            {list.map(d => { const rs = rowsOf(d), y = sum(yr(rs));
              return (
                <div key={d.id || d.name} className="flex items-center gap-1">
                <button onClick={() => open(d)} className="flex-1 min-w-0 text-left py-2 flex items-center gap-2 hover:bg-slate-50 rounded-lg px-1">
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-semibold text-slate-800 truncate">{d.name}
                      {hasSk(d) ? <span className="ml-1 text-[10px] font-bold text-amber-700" title="Sankalpam details">🙏</span> : null}
                      {d.giftAid ? <span className="ml-1 text-[10px] font-bold bg-emerald-100 text-emerald-700 px-1 rounded">GA</span> : null}</div>
                    <div className="text-[11px] text-slate-400 truncate">{[d.contact, d.email].filter(Boolean).join(" · ") || "No phone or email"}</div>
                    <div className="flex flex-wrap gap-1 mt-0.5">{streamsOf(rs).map(k => <span key={k} className={"text-[10px] font-bold px-1.5 py-0.5 rounded-full border " + STREAM_BADGE[k]}>{badge(k).icon} {badge(k).short}</span>)}</div>
                  </div>
                  <div className="text-right flex-shrink-0">
                    <div className="text-sm font-bold text-slate-800">{y ? gbp0(y) : "—"}</div>
                    <div className="text-[10px] text-slate-400">{sum(rs) && sum(rs) !== y ? gbp0(sum(rs)) + " in all" : year}</div>
                  </div>
                </button>
                <button onClick={() => open(d, true)} className="text-slate-300 hover:text-red-600 px-1.5 py-2 text-sm flex-shrink-0" title={"Delete " + d.name} aria-label={"Delete " + d.name}>🗑</button>
                </div>); })}
          </div>)}
      </div>

      {looseList.length > 0 && (
        <div className="bg-white rounded-2xl border border-amber-200 shadow-sm">
          <button onClick={() => setShowLoose(!showLoose)} className="w-full flex items-center gap-2 p-4 text-left flex-wrap">
            <span className="flex-1 min-w-[12rem]"><span className="block font-bold text-slate-800 text-sm">⚠️ {looseList.length} name{looseList.length === 1 ? "" : "s"} in the records but not in the donor list</span>
              <span className="block text-xs text-slate-500">From Rota Report donations, bookings, standing orders or sponsorships. Add them so their details are kept in one place.</span></span>
            <span className={"text-xs font-bold px-3 py-1.5 rounded-lg " + (showLoose ? "bg-slate-100 text-slate-600" : "bg-amber-100 text-amber-800")}>{showLoose ? "Hide ▲" : "Show ▼"}</span>
          </button>
          {showLoose && <div className="px-4 pb-4 space-y-2">
            <button onClick={() => addLoose(looseList)} className="bg-amber-600 hover:bg-amber-700 text-white px-3 py-1.5 rounded-lg text-xs font-bold">+ Add all {looseList.length}</button>
            <div className="divide-y divide-slate-100">
              {looseList.map(l => (
                <div key={l.name} className="py-1.5 flex items-center gap-2">
                  <div className="flex-1 min-w-0"><div className="text-sm text-slate-800 truncate">{l.name}</div>
                    <div className="flex flex-wrap gap-1">{streamsOf(l.rows).map(k => <span key={k} className={"text-[10px] font-bold px-1.5 py-0.5 rounded-full border " + STREAM_BADGE[k]}>{badge(k).short}</span>)}
                      <span className="text-[11px] text-slate-400">{gbp0(sum(l.rows))}</span></div></div>
                  <button onClick={() => addLoose([l])} className="text-xs font-bold text-indigo-600 px-2">+ Add</button>
                </div>))}
            </div>
          </div>}
        </div>)}
    </div>
  );
}
