function BudgetsPanel({ budgets = [], upBudgets, sponsorships = [], upSponsorships, specials = [], rotaSheets = [], hundi = [], config = {}, showToast, sevas = [], standingOrders = [] }) {
  const thisYear = new Date().getFullYear();
  const order = (a, b) => a.year - b.year || (a.kind === b.kind ? (a.date || "").localeCompare(b.date || "") : a.kind === "yearly" ? -1 : 1);
  const sorted = budgets.slice().sort(order);
  // default: the first budget from this year on (this year has none → next year's), else the latest
  // every budget is folded; tapping one opens it (and folds the one that was open)
  const [selId, setSelId] = useState("");
  const b = budgets.find(x => x.id === selId) || null;
  const [draft, setDraft] = useState(null);           // lines being changed, until Save
  const [per, setPer] = useState("year");
  const [adding, setAdding] = useState(null);         // { itemId, qty, unit, rate }
  const [openLine, setOpenLine] = useState(null);
  const [hdr, setHdr] = useState(null);               // new / rename budget
  const [delAsk, setDelAsk] = useState(false);
  const items = sponsorships.filter(a => !a.serviceId).slice().sort((x, y) => x.name.localeCompare(y.name));
  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas, standingOrders, { specials, hundi, config });
  const lines = draft || (b ? b.lines || [] : []);
  const fd = b ? funding[b.id] || { total: 0, lines: {}, rows: [] } : { total: 0, lines: {}, rows: [] };
  const P = BUDGET_PERIODS.find(x => x[0] === per) || BUDGET_PERIODS[0], div = b && b.kind !== "occasion" ? P[2] : 1;
  const money = n => { const v = n / div; return Math.abs(v) < 100 && Math.round(v * 100) % 100 ? "£" + v.toFixed(2) : gbp0(v); };
  const pc = (x, of) => of > 0 ? Math.round(x * 100 / of) + "%" : "—";
  const cost = lines.reduce((t, l) => t + lineCost(l), 0), got = fd.total, left = cost - got;
  const metOf = l => (fd.lines || {})[l.id] || 0;
  const loose = Math.max(0, got - lines.reduce((t, l) => t + metOf(l), 0));
  const setL = (id, k, v) => setDraft(lines.map(l => l.id === id ? { ...l, [k]: v } : l));
  const ic = "w-full border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const lbl = "block text-[11px] font-semibold text-slate-500";
  const choose = id => { if (draft) return showToast("Save or discard the changes first", "error"); setSelId(selId === id ? "" : id); setOpenLine(null); setHdr(null); setAdding(null); setDelAsk(false); };

  // an item can be in a budget only once (by link or by the same name)
  const inBudget = x => lines.some(l => { const it = lineItemOf(items, l); return (it && it.id === x.id) || lineName(l).trim().toLowerCase() === x.name.trim().toLowerCase(); });
  const addItem = () => { const it = items.find(x => x.id === adding.itemId);
    if (!it) return showToast("Choose the item", "error");
    if (inBudget(it)) return showToast(it.name + " is already in this budget — tap its row to change it", "error");
    if (!(parseFloat(adding.qty) > 0) || !(parseFloat(adding.rate) >= 0) || adding.rate === "") return showToast("Enter how many and the cost", "error");
    setDraft([...lines, { id: uid(), itemId: it.id, label: it.name, cat: it.cat || "Pooja items", qty: adding.qty, unit: adding.unit, rate: (parseFloat(adding.rate) || 0).toFixed(2) }]);
    setAdding(null); };
  // lines not tied to a sponsorable item yet: one tap makes each an item (an item of the same name is tied, else created)
  const untied = draft ? [] : lines.filter(l => !l.itemId && (l.label || "").trim());
  const [tieOpen, setTieOpen] = useState(false);
  const tieAll = () => { let sp = sponsorships.slice(); const tie = {};
    untied.forEach(l => { const nm = l.label.trim(), it = lineItemOf(sp, l), same = sp.find(x => !x.serviceId && x.name.trim().toLowerCase() === nm.toLowerCase());
      if (same) tie[l.id] = same.id;
      else if (it && !Object.values(tie).includes(it.id)) { sp = sp.map(x => x.id === it.id ? { ...x, name: nm } : x); tie[l.id] = it.id; }
      else { const id = uid(); sp.push({ id, name: nm, cat: l.cat && l.cat !== "Other" ? l.cat : "Pooja items", notes: "", donations: [] }); tie[l.id] = id; } });
    let bg = budgets.map(x => x.id === b.id ? { ...x, lines: (x.lines || []).map(l => tie[l.id] ? { ...l, itemId: tie[l.id], label: l.label.trim() } : l) } : x);
    // a renamed item's lines in other budgets follow
    Object.values(tie).forEach(id => { const it = sp.find(x => x.id === id); bg = renameItemAll(sp, bg, id, it.name).bg; });
    upSponsorships(sp); upBudgets(bg); setTieOpen(false); showToast(untied.length + " line" + (untied.length === 1 ? " is" : "s are") + " now sponsorable item" + (untied.length === 1 ? "" : "s")); };
  const saveLines = () => {
    // a renamed line renames its item (and that item's lines in other budgets)
    const old = b.lines || [], tied = draft.map(l => { const o = old.find(x => x.id === l.id), it = lineItemOf(items, o || l) || lineItemOf(items, l); return { l: it && !l.itemId ? { ...l, itemId: it.id } : l, it }; });
    for (const { l } of tied) if (!(l.label || "").trim()) return showToast("Every item needs a name", "error");
    const ren = tied.filter(({ l, it }) => it && l.label.trim() !== it.name);
    for (const { l, it } of ren) if (items.some(x => x.id !== it.id && x.name.trim().toLowerCase() === l.label.trim().toLowerCase())) return showToast("There's already an item called " + l.label.trim() + " — use Merge in Sponsorships → Items that can be sponsored", "error");
    let sp = sponsorships, bg = budgets.map(x => x.id === b.id ? { ...x, lines: tied.map(z => ({ ...z.l, label: z.l.label.trim() })) } : x);
    ren.forEach(({ l, it }) => { const r = renameItemAll(sp, bg, it.id, l.label.trim()); sp = r.sp; bg = r.bg; });
    if (ren.length) upSponsorships(sp);
    upBudgets(bg); setDraft(null); setOpenLine(null); showToast("Budget saved" + (ren.length ? " — " + ren.length + " item" + (ren.length === 1 ? "" : "s") + " renamed" : "")); };
  const saveHdr = () => { const yr = parseInt(hdr.year), name = (hdr.name || "").trim();
    if (!(yr > 2000)) return showToast("Enter the year", "error");
    if (!name) return showToast("Enter a name for the budget", "error");
    if (budgets.some(x => x.year === yr && x.id !== hdr.id && x.name.trim().toLowerCase() === name.toLowerCase())) return showToast("There's already a budget called " + name + " for " + yr, "error");
    if (hdr.kind === "yearly" && budgets.some(x => x.kind === "yearly" && x.year === yr && x.id !== hdr.id)) return showToast("There's already a running-costs budget for " + yr, "error");
    const picks = hdr.picks || {}, newLines = [];
    for (const it of items) { const pk = picks[it.id]; if (!pk) continue;
      if (!(parseFloat(pk.qty) > 0) || pk.rate === "" || !(parseFloat(pk.rate) >= 0)) return showToast("Enter how many and the cost for " + it.name, "error");
      newLines.push({ id: uid(), itemId: it.id, label: it.name, cat: it.cat || "Pooja items", qty: pk.qty, unit: pk.unit, rate: (parseFloat(pk.rate) || 0).toFixed(2) }); }
    const { picks: _p, ...rec0 } = hdr, rec = { ...rec0, year: yr, name };
    if (hdr.id) upBudgets(budgets.map(x => x.id === hdr.id ? { ...x, ...rec } : x));
    else { const id = uid(); upBudgets([...budgets, { ...rec, id, lines: newLines, notes: "" }]); setSelId(id); setDraft(null); setOpenLine(null); setAdding(null); setDelAsk(false); }
    setHdr(null); showToast(hdr.id ? "Budget updated" : "Budget created" + (newLines.length ? " with " + newLines.length + " item" + (newLines.length === 1 ? "" : "s") : " — now add its items")); };
  const UNIT_QTY = { weeks: "52", months: "12", quarters: "4", "half-years": "2" };
  const qtyFor = u => UNIT_QTY[u] || "1";
  const pickDef = it => { const unit = lineKind({ cat: it.cat || "Pooja items" }).unit; return { qty: qtyFor(unit), unit, rate: "" }; };
  const togglePick = it => { const pk = { ...(hdr.picks || {}) }; if (pk[it.id]) delete pk[it.id]; else pk[it.id] = pickDef(it); setHdr({ ...hdr, picks: pk }); };
  const setPick = (id, k, v) => setHdr({ ...hdr, picks: { ...hdr.picks, [id]: { ...hdr.picks[id], [k]: v } } });
  const remove = () => {
    upBudgets(budgets.filter(x => x.id !== b.id));
    if (sponsorships.some(a => (a.donations || []).some(d => (d.budgetLinks || []).some(l => l.budgetId === b.id))))
      upSponsorships(sponsorships.map(a => ({ ...a, donations: (a.donations || []).map(d => d.budgetLinks ? { ...d, budgetLinks: d.budgetLinks.filter(l => l.budgetId !== b.id) } : d) })));
    setDelAsk(false); setSelId(""); showToast("Budget removed"); };
  const pdf = () => {
    const rows = lines.map(l => { const k = lineKind(l), m = metOf(l);
      return { cells: [escHtml(lineName(l)) + "<br><small>" + (parseFloat(l.qty) || 0) + " " + unitOf(k, l.qty) + " × " + gbpRate(parseFloat(l.rate) || 0) + "</small>", money(lineCost(l)), money(m), money(Math.max(0, lineCost(l) - m)), pc(m, lineCost(l))] }; });
    if (loose > 0) rows.push({ cls: "sub", cells: ["Other money (not tied to an item)", "", money(loose), "", ""] });
    rows.push({ cls: "tot", cells: ["Total", money(cost), money(got), money(Math.max(0, left)), pc(got, cost)] });
    if (!printTableReport({ title: budgetLabel(b) + (div > 1 ? " — per " + P[1].toLowerCase() : ""), config, fileTitle: "Budget " + budgetLabel(b),
      head: [["Item", 40], ["Budget", 15, "r"], ["Met", 15, "r"], ["Left", 15, "r"], ["%", 10, "r"]], rows,
      stats: [["Total budget", money(cost)], ["Received", money(got) + " (" + pc(got, cost) + ")"], [left > 0 ? "Still needed" : "Over", money(Math.abs(left)) + " (" + pc(Math.abs(left), cost) + ")"]] })) showToast("Allow pop-ups to print", "error"); };
  const occasions = hdr ? specials.filter(sp => new Date(sp.date).getFullYear() === parseInt(hdr.year)).sort((x, y) => new Date(x.date) - new Date(y.date)) : [];
  const hasYearly = y => budgets.some(x => x.kind === "yearly" && x.year === parseInt(y) && (!hdr || x.id !== hdr.id));
  const tile = (t, v, sub, c) => <div className={"rounded-xl p-2.5 " + (c || "bg-slate-50")}><div className="text-[11px] text-slate-500">{t}</div><div className="text-base sm:text-lg font-black text-slate-800 leading-tight">{v}</div>{sub && <div className="text-[11px] font-bold text-slate-500">{sub}</div>}</div>;

  return (
    <div className="bg-white rounded-2xl border border-indigo-200 shadow-sm p-4 space-y-3">
      <div className="flex items-center gap-2 flex-wrap">
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">📒 Budgets</h3>
        <span className="flex-1"/>
        {!hdr && <button onClick={()=>{ if (draft) return showToast("Save or discard the changes first", "error"); setHdr({ kind: "general", year: thisYear, name: "", date: "", specialKey: "", picks: {} }); }}
          className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ New budget</button>}
      </div>

      {hdr && (
        <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 space-y-2">
          <div className="text-xs font-bold text-indigo-800">{hdr.id ? "Rename budget" : "New budget"}</div>
          <div className="grid grid-cols-3 gap-2">
            <label className={lbl + " col-span-2"}>Name *<input value={hdr.name} onChange={e=>setHdr({ ...hdr, name: e.target.value })} placeholder="e.g. Temple running costs, Diwali, New shrine" className={ic} autoFocus/></label>
            <label className={lbl}>Year<input type="number" value={hdr.year} onChange={e=>setHdr({ ...hdr, year: e.target.value })} className={ic}/></label>
          </div>
          <label className={lbl}>Linked to (optional)<select value={hdr.kind === "occasion" ? "occ:" + (hdr.specialKey || "") : hdr.kind}
              onChange={e=>{ const v = e.target.value;
                if (v.startsWith("occ:")) { const sp = specials.find(x => x.key === v.slice(4));
                  setHdr({ ...hdr, kind: "occasion", specialKey: sp ? sp.key : "", date: sp ? new Date(sp.date).toISOString().slice(0, 10) : hdr.date, name: hdr.name || (sp ? sp.label || sp.tag || "" : "") }); }
                else setHdr({ ...hdr, kind: v, specialKey: "", date: "", name: hdr.name || (v === "yearly" ? "Temple running costs" : "") }); }} className={ic}>
            <option value="general">Nothing — a budget of its own</option>
            {(hdr.kind === "yearly" || !hasYearly(hdr.year)) && <option value="yearly">The year's running costs (standing orders, Rota Report income)</option>}
            <option value="occ:">A special occasion (type the date)</option>
            {occasions.map(sp => <option key={sp.key} value={"occ:" + sp.key}>Occasion: {sp.label || sp.tag} — {new Date(sp.date).toLocaleDateString("en-GB", { day: "numeric", month: "short" })}</option>)}
          </select></label>
          {hdr.kind === "occasion" && !hdr.specialKey && <label className={lbl}>Date<input type="date" value={hdr.date || ""} onChange={e=>setHdr({ ...hdr, date: e.target.value })} className={ic}/></label>}
          {!hdr.id && <div className="space-y-1">
            <div className={lbl}>Items from the sponsorable items list — tick the ones in this budget</div>
            {!items.length && <p className="text-[11px] text-amber-700">No sponsorable items yet — add them in Temple Admin → Sponsorships → Items that can be sponsored. You can also add items to the budget later.</p>}
            <div className="max-h-80 overflow-y-auto bg-white rounded-lg border border-slate-200 divide-y divide-slate-100">
              {items.map(it => { const pk = (hdr.picks || {})[it.id], k = lineKind({ cat: it.cat || "Pooja items", unit: pk ? pk.unit : undefined });
                return <div key={it.id} className={"px-2 py-1.5 " + (pk ? "bg-indigo-50/60" : "")}>
                  <label className="flex items-center gap-2 text-sm text-slate-800 cursor-pointer"><input type="checkbox" checked={!!pk} onChange={()=>togglePick(it)}/><span className="flex-1">{it.name}</span>
                    {pk && <span className="text-xs font-bold text-slate-600">{gbp0((parseFloat(pk.qty) || 0) * (parseFloat(pk.rate) || 0))}</span>}</label>
                  {pk && <div className="grid grid-cols-3 gap-2 mt-1 pl-6">
                    <label className={lbl}>How many<input type="number" min="0" value={pk.qty} onChange={e=>setPick(it.id, "qty", e.target.value)} className={ic}/></label>
                    <label className={lbl}>Per<select value={pk.unit} onChange={e=>setHdr({ ...hdr, picks: { ...hdr.picks, [it.id]: { ...pk, unit: e.target.value, qty: pk.qty === qtyFor(pk.unit) ? qtyFor(e.target.value) : pk.qty } } })} className={ic}>{LINE_UNITS.map(u => <option key={u} value={u}>{u}</option>)}</select></label>
                    <label className={lbl}>{k.rate}<input type="number" min="0" step="0.01" value={pk.rate} onChange={e=>setPick(it.id, "rate", e.target.value)} className={ic}/></label>
                  </div>}
                </div>; })}
            </div>
            {Object.keys(hdr.picks || {}).length > 0 && <div className="text-xs font-bold text-slate-700 text-right">{Object.keys(hdr.picks).length} item{Object.keys(hdr.picks).length === 1 ? "" : "s"} · Total {gbp0(Object.values(hdr.picks).reduce((t, pk) => t + (parseFloat(pk.qty) || 0) * (parseFloat(pk.rate) || 0), 0))}</div>}
          </div>}
          <div className="flex gap-2"><button onClick={saveHdr} className="flex-1 bg-indigo-600 text-white rounded-lg py-2 text-sm font-bold">{hdr.id ? "Save" : "Create budget"}</button>
            <button onClick={()=>setHdr(null)} className="flex-1 bg-white border border-slate-200 text-slate-600 rounded-lg py-2 text-sm">Cancel</button></div>
        </div>)}

      {!sorted.length && <p className="text-sm text-slate-400 py-4 text-center">No budgets yet — tap <b>+ New budget</b>.</p>}
      {sorted.map(x => { const op = !!b && b.id === x.id, xc = (x.lines || []).reduce((t, l) => t + lineCost(l), 0), xg = (funding[x.id] || {}).total || 0;
        return (
      <div key={x.id} className={"rounded-xl border " + (op ? "border-indigo-300 shadow-sm" : "border-slate-200")}>
        <button onClick={()=>choose(x.id)} className={"w-full flex items-center gap-2 px-3 py-2.5 text-left rounded-xl " + (op ? "bg-indigo-50" : "hover:bg-slate-50")}>
          <span className={"text-slate-400 text-xs transition-transform " + (op ? "rotate-90" : "")}>▶</span>
          <span className="flex-1 min-w-0"><span className="block font-bold text-slate-800 text-sm truncate">{x.year} — {x.name}{x.kind === "occasion" ? " ★" + (x.date ? " " + shortDay(x.date) : "") : ""}</span>
            <span className="block text-[11px] text-slate-500">{(x.lines || []).length} item{(x.lines || []).length === 1 ? "" : "s"} · Budget {gbp0(xc)} · Received {gbp0(xg)}</span></span>
          <span className={"text-xs font-black " + (xc > 0 && xg >= xc ? "text-emerald-700" : xc > 0 && xg * 2 >= xc ? "text-amber-600" : "text-slate-500")}>{pc(xg, xc)}</span>
        </button>
        {op && <div className="p-3 pt-2 space-y-3 border-t border-indigo-100">

        <div className="grid grid-cols-3 gap-2">
          {tile("Total budget", money(cost), div > 1 ? "per " + P[1].toLowerCase() : "100%")}
          {tile("Received", money(got), pc(got, cost), "bg-emerald-50")}
          {tile(left > 0 ? "Difference" : left < 0 ? "Over budget" : "Fully met", money(Math.abs(left)), pc(Math.abs(left), cost), left > 0 ? "bg-red-50" : "bg-emerald-50")}
        </div>
        {fd.promised > 0 && <div className="text-[11px] text-amber-800 bg-amber-50 rounded-lg px-2.5 py-1.5">⏳ <b>{money(fd.promised)}</b> promised by sponsors — not in Received until the money arrives.</div>}
        {fd.expected > 0 && <div className="text-[11px] text-indigo-700 bg-indigo-50 rounded-lg px-2.5 py-1.5">🏦 Received includes <b>{money(fd.expected)}</b> expected from standing orders for the months still to come.</div>}
        <div className="h-2 bg-slate-100 rounded-full overflow-hidden"><div className={"h-full " + (got >= cost ? "bg-emerald-500" : "bg-amber-500")} style={{ width: (cost > 0 ? Math.min(100, got / cost * 100) : 0) + "%" }}/></div>

        {untied.length > 0 && <div className="bg-amber-50 border border-amber-200 rounded-xl p-2.5 text-xs space-y-1.5">
          <div className="flex items-center gap-2"><span className="flex-1 text-amber-900"><b>{untied.length}</b> line{untied.length === 1 ? " isn't a sponsorable item" : "s aren't sponsorable items"} yet, so {untied.length === 1 ? "it" : "they"} can't be chosen in Sponsorships.</span>
            <button onClick={()=>setTieOpen(!tieOpen)} className="text-amber-800 font-bold">{tieOpen ? "Hide" : "See"}</button></div>
          {tieOpen && <><div className="space-y-0.5">{untied.map(l => { const it = lineItemOf(items, l); return <div key={l.id} className="text-slate-700"><b>{l.label}</b> <span className="text-slate-400">{it ? "— ties to " + it.name + (it.name !== l.label.trim() ? " (renamed to this)" : "") : "— new item"}</span></div>; })}</div>
            <button onClick={tieAll} className="w-full bg-amber-600 hover:bg-amber-700 text-white rounded-lg py-2 font-bold">Make {untied.length === 1 ? "it a sponsorable item" : "them sponsorable items"}</button></>}
        </div>}
        {b.kind !== "occasion" && <div className="flex bg-slate-100 rounded-lg p-0.5 gap-0.5">
          {BUDGET_PERIODS.map(([k, l]) => <button key={k} onClick={()=>setPer(k)} className={"flex-1 px-1 py-1.5 rounded-md text-[11px] sm:text-xs font-semibold " + (per === k ? "bg-white text-indigo-700 shadow-sm" : "text-slate-500")}>{{ year: "Yearly", half: "Half-yearly", quarter: "Quarterly", month: "Monthly", week: "Weekly" }[k] || l}</button>)}
        </div>}

        <table className="w-full text-xs">
          <thead><tr className="border-b-2 border-slate-200 text-[10px] text-slate-500 uppercase tracking-wide">
            <th className="text-left py-1.5">Item</th><th className="text-right px-1">Budget</th><th className="text-right px-1">Met</th><th className="text-right px-1">Left</th><th className="text-right pl-1">%</th></tr></thead>
          <tbody>
            {lines.length === 0 && <tr><td colSpan="5" className="py-4 text-center text-slate-400">No items yet — tap <b>+ Add item</b>.</td></tr>}
            {lines.slice().sort((x, y) => lineName(x).localeCompare(lineName(y))).map(l => { const k = lineKind(l), c = lineCost(l), m = metOf(l), p = c > 0 ? Math.round(m * 100 / c) : 0, op = openLine === l.id;
              return (<React.Fragment key={l.id}>
                <tr onClick={()=>setOpenLine(op ? null : l.id)} className={"border-b border-slate-100 cursor-pointer align-top " + (op ? "bg-indigo-50" : "")}>
                  <td className="py-1.5 pr-1"><div className="font-semibold text-slate-800 text-[13px]">{lineName(l)}</div>{(() => { const it = lineItemOf(items, l); return it && it.name.toLowerCase() !== lineName(l).toLowerCase() ? <div className="text-[10px] text-indigo-600">🤝 {it.name}</div> : null; })()}<div className="text-[10px] text-slate-400">{(parseFloat(l.qty) || 0)} {unitOf(k, l.qty)} × {gbpRate(parseFloat(l.rate) || 0)}</div></td>
                  <td className="text-right px-1 py-1.5 font-semibold whitespace-nowrap">{money(c)}</td>
                  <td className="text-right px-1 py-1.5 text-emerald-700 whitespace-nowrap">{money(m)}</td>
                  <td className={"text-right px-1 py-1.5 whitespace-nowrap " + (c - m > 0 ? "text-red-600" : "text-emerald-700")}>{money(Math.max(0, c - m))}</td>
                  <td className="text-right pl-1 py-1.5"><span className={"font-bold " + (p >= 100 ? "text-emerald-700" : p >= 50 ? "text-amber-600" : "text-red-600")}>{c > 0 ? p + "%" : "—"}</span></td>
                </tr>
                {op && <tr className="bg-indigo-50 border-b border-indigo-100"><td colSpan="5" className="p-2">
                  <label className={lbl + " mb-2"}>Name{lineItemOf(items, l) ? " (also renames the sponsorable item)" : ""}<input value={l.label || ""} onChange={e=>setL(l.id, "label", e.target.value)} className={ic}/></label>
                  <div className="grid grid-cols-3 gap-2 items-end">
                    <label className={lbl}>How many<input type="number" min="0" value={l.qty} onChange={e=>setL(l.id, "qty", e.target.value)} className={ic}/></label>
                    <label className={lbl}>Per<select value={k.unit} onChange={e=>setL(l.id, "unit", e.target.value)} className={ic}>{LINE_UNITS.map(u => <option key={u} value={u}>{u}</option>)}</select></label>
                    <label className={lbl}>{k.rate}<input type="number" min="0" step="0.01" value={l.rate} onChange={e=>setL(l.id, "rate", e.target.value)} className={ic}/></label>
                  </div>
                  <div className="flex items-center gap-3 pt-2 text-xs"><span className="font-bold text-slate-700">Total {gbp0(c)}</span><span className="flex-1"/>
                    <button onClick={()=>{ setDraft(lines.filter(x => x.id !== l.id)); setOpenLine(null); }} className="text-red-600 font-semibold">Remove item</button>
                    <button onClick={()=>setOpenLine(null)} className="text-indigo-600 font-semibold">Done</button></div>
                </td></tr>}
              </React.Fragment>); })}
            {loose > 0 && <tr className="border-b border-slate-100 text-slate-500"><td className="py-1.5 italic">Other money (not tied to an item)</td><td/><td className="text-right px-1 text-emerald-700">{money(loose)}</td><td/><td/></tr>}
          </tbody>
          {lines.length > 0 && <tfoot><tr className="border-t-2 border-slate-200 font-black text-slate-800">
            <td className="py-1.5">Total</td><td className="text-right px-1 whitespace-nowrap">{money(cost)}</td><td className="text-right px-1 text-emerald-700 whitespace-nowrap">{money(got)}</td>
            <td className="text-right px-1 text-red-600 whitespace-nowrap">{money(Math.max(0, left))}</td><td className="text-right pl-1">{pc(got, cost)}</td></tr></tfoot>}
        </table>

        {adding ? (() => { const it = items.find(x => x.id === adding.itemId), k = lineKind({ cat: it ? it.cat || "Pooja items" : "Pooja items", unit: adding.unit });
          return (
          <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 space-y-2">
            <label className={lbl}>Sponsorable item<select value={adding.itemId} onChange={e=>{ const x = items.find(y => y.id === e.target.value); setAdding({ ...adding, itemId: e.target.value, unit: x ? lineKind({ cat: x.cat || "Pooja items" }).unit : adding.unit }); }} className={ic}>
              <option value="">Choose…</option>
              {items.filter(x => !inBudget(x)).map(x => <option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
            <div className="grid grid-cols-3 gap-2">
              <label className={lbl}>How many<input type="number" min="0" value={adding.qty} onChange={e=>setAdding({ ...adding, qty: e.target.value })} className={ic}/></label>
              <label className={lbl}>Per<select value={adding.unit} onChange={e=>setAdding({ ...adding, unit: e.target.value })} className={ic}>{LINE_UNITS.map(u => <option key={u} value={u}>{u}</option>)}</select></label>
              <label className={lbl}>{k.rate}<input type="number" min="0" step="0.01" value={adding.rate} onChange={e=>setAdding({ ...adding, rate: e.target.value })} className={ic}/></label>
            </div>
            <div className="flex items-center gap-2"><span className="text-sm font-black text-slate-800 flex-1">Total {gbp0((parseFloat(adding.qty) || 0) * (parseFloat(adding.rate) || 0))}</span>
              <button onClick={addItem} className="bg-indigo-600 text-white px-4 py-2 rounded-lg text-xs font-bold">Add</button>
              <button onClick={()=>setAdding(null)} className="text-xs text-slate-500 px-2">Cancel</button></div>
            {items.length > 0 && !items.some(x => !inBudget(x)) && <p className="text-[11px] text-amber-700">Every sponsorable item is already in this budget.</p>}
            {!items.length && <p className="text-[11px] text-amber-700">No sponsorable items yet — add them in Temple Admin → Sponsorships → Items that can be sponsored.</p>}
          </div>); })()
          : <button onClick={()=>{ setAdding({ itemId: "", qty: b.kind !== "occasion" ? "52" : "1", unit: b.kind !== "occasion" ? "weeks" : "items", rate: "" }); setOpenLine(null); }}
              className="w-full border-2 border-dashed border-indigo-300 text-indigo-700 rounded-xl py-2.5 text-sm font-bold hover:bg-indigo-50">+ Add item</button>}

        {draft && <div className="sticky bottom-2 flex gap-2 bg-white/95 border border-amber-300 rounded-xl p-2 shadow-lg">
          <span className="text-xs text-amber-800 font-semibold self-center flex-1">Changes not saved yet</span>
          <button onClick={saveLines} className="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-lg text-sm font-bold">Save budget</button>
          <button onClick={()=>{ setDraft(null); setOpenLine(null); }} className="text-xs text-slate-500 px-2">Discard</button></div>}

        {!draft && !hdr && <div className="flex gap-3 text-xs pt-1 flex-wrap">
          <button onClick={pdf} className="text-slate-600 font-semibold">🖨 PDF</button>
          <button onClick={()=>setHdr({ id: b.id, kind: b.kind, year: b.year, name: b.name, date: b.date || "", specialKey: b.specialKey || "" })} className="text-indigo-600 font-semibold">✏️ Rename</button>
          <span className="flex-1"/>
          {delAsk ? <><span className="text-slate-600">Delete {budgetLabel(b)}?</span><button onClick={remove} className="bg-red-600 text-white px-2 py-0.5 rounded font-bold">Delete</button><button onClick={()=>setDelAsk(false)} className="text-slate-500">Keep</button></>
            : <button onClick={()=>setDelAsk(true)} className="text-red-500">Delete budget</button>}
        </div>}
        </div>}
      </div>); })}
    </div>
  );
}

