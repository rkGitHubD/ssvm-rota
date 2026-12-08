# Sponsorship form, compact and tidy: numbered section cards; on a laptop 4 short columns, on a phone one box under another.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()

# ── section 3 (payment + Gift Aid)
a = s.index("function SponsorPayment(")
a = s.index("  return (\n", a); b = s.index("\n  );\n}\n", a) + len("\n  );\n}\n")
s = s[:a] + '''  return (
    <div className="bg-white border border-slate-200 rounded-xl shadow-sm">
      <div className="flex items-center gap-2 px-4 py-2.5 border-b border-slate-100 bg-slate-50 rounded-t-xl">
        <span className="w-5 h-5 rounded-full bg-indigo-600 text-white text-[11px] font-bold flex items-center justify-center">3</span>
        <span className="text-xs font-bold uppercase tracking-wider text-slate-600">Payment and Gift Aid</span></div>
      <div className="p-4 grid grid-cols-1 lg:grid-cols-2 gap-x-4 gap-y-3">
        <div>
          <div className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wide">Paid by *</div>
          <div className="mt-1 flex rounded-md border border-slate-300 overflow-hidden">{Object.keys(PAY_LABEL).map((k, i) => <button key={k} type="button" onClick={()=>setF({ ...f, pay: k })}
            className={"flex-1 px-3 py-1.5 text-sm font-semibold " + (i ? "border-l border-slate-300 " : "") + (f.pay === k ? "bg-indigo-600 text-white" : "bg-white text-slate-700 hover:bg-slate-50")}>{PAY_LABEL[k]}</button>)}</div>
        </div>
        <div>
          <div className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wide">Status</div>
          <div className={"mt-1 rounded-md border px-2.5 py-1.5 flex items-center gap-2 flex-wrap " + (rec || legacy ? "bg-emerald-50 border-emerald-200" : "bg-amber-50 border-amber-200")}>
            <span className="flex-1 min-w-[9rem] text-sm">{rec ? <><b className="text-emerald-700">✅ Received</b><span className="text-xs text-slate-600"> · {f.receivedOn ? shortDay(f.receivedOn) : ""}{f.receivedBy ? " · " + f.receivedBy : ""}</span></>
              : legacy ? <><b className="text-emerald-700">✅ Received</b><span className="text-xs text-slate-500"> · before status was kept</span></>
              : <><b className="text-amber-700">⏳ Promised</b><span className="text-xs text-slate-500"> · until the money arrives</span></>}</span>
            {canConfirm ? (rec || legacy
                ? <button type="button" onClick={()=>mark(false)} className="text-xs text-slate-500 underline">Back to Promised</button>
                : <button type="button" onClick={()=>mark(true)} className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold px-2.5 py-1 rounded-md">Mark as received</button>)
              : !rec && !legacy && <span className="text-[11px] text-slate-500">The treasurer marks it received.</span>}
          </div>
        </div>
        <div className="lg:col-span-2"><GiftAidFields on={!!f.giftAid} house={f.gaHouse} postcode={f.gaPostcode} amount={f.amount} org={org}
          onChange={(k, v) => setF({ ...f, [{ orderGiftAid: "giftAid", orderGaHouse: "gaHouse", orderGaPostcode: "gaPostcode" }[k]]: v })}/></div>
      </div>
    </div>
  );
}
''' + s[b:]

# ── sections 1 and 2
a = s.index("function SponsorshipForm(")
def sub(old, new):
    global s
    i = s.index(old, a); assert s.count(old, a, s.index("\n}\n", a)) == 1, old[:80]; s = s[:i] + new + s[i + len(old):]
sub('''  const ic = "w-full border border-slate-200 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const lbl = "text-xs font-semibold text-slate-600";''',
'''  const icRow = "border border-slate-300 rounded-md px-2.5 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-200 focus:border-indigo-400";
  const ic = "w-full mt-1 " + icRow;
  const lbl = "block text-[11px] font-semibold text-slate-500 uppercase tracking-wide";
  const full = "sm:col-span-2 lg:col-span-4";
  const grid = "p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-4 gap-y-3";
  const head = (n, t, extra) => <div className="flex items-center gap-2 px-4 py-2.5 border-b border-slate-100 bg-slate-50 rounded-t-xl">
    <span className="w-5 h-5 rounded-full bg-indigo-600 text-white text-[11px] font-bold flex items-center justify-center">{n}</span>
    <span className="text-xs font-bold uppercase tracking-wider text-slate-600">{t}</span>{extra}</div>;''')
r0 = s.index("  return (\n", s.index("const plusThis", a)); r1 = s.index("\n  );\n}\n", r0) + len("\n  );\n}\n")
s = s[:r0] + '''  return (
    <div className="space-y-3 max-w-5xl">
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm">
      {head(1, "What is being sponsored", <span className="ml-auto text-[11px] text-slate-500">{dates.length ? dates.length + " day" + (dates.length > 1 ? "s" : "") + ": " + shortDay(dates[0]) + (dates.length > 1 ? " – " + shortDay(dates[dates.length-1]) : "") : "No dates yet"}</span>)}
      <div className={grid}>
      <label className={lbl + " sm:col-span-2"}>Sponsoring item *
        <select value={f.itemKey} onChange={e=>setF({...f,itemKey:e.target.value})} className={ic}>
          <option value="">Choose an item…</option>
          {choices.slice().sort((x, y) => x.name.localeCompare(y.name)).map(a => <option key={a.id} value={"a:"+a.id}>{a.name}</option>)}
        </select>
        {choices.length === 0 && <span className="block mt-1 text-[11px] font-normal normal-case tracking-normal text-amber-700">No items in the {bYears.join(" or ")} budget yet — add them in Finance → Budgets</span>}</label>
      <label className={lbl}>Amount £ *<input type="number" min="0" step="0.01" value={f.amount} onChange={e=>setF({...f,amount:e.target.value})} placeholder="0.00" className={ic}/></label>
      <label className={lbl}>How often
        <select value={f.frequency} onChange={e=>setF({...f,frequency:e.target.value})} className={ic}>
          {FREQ_OPTIONS.map(x => <option key={x} value={x}>{x.charAt(0).toUpperCase()+x.slice(1)}</option>)}
        </select></label>
      {f.frequency === "one-off" ? (
        <div className={full}>
          <div className={lbl}>Date(s) *</div>
          <div className="mt-1 flex gap-2 flex-wrap items-center">
            <input type="date" value={oneDate} onChange={e=>setOneDate(e.target.value)} className={icRow}/>
            <button type="button" onClick={()=>{ if (oneDate && !(f.rotaDates||[]).includes(oneDate)) setF({...f,rotaDates:[...(f.rotaDates||[]),oneDate]}); setOneDate(""); }}
              className="text-xs bg-white border border-indigo-300 text-indigo-700 hover:bg-indigo-50 px-3 py-1.5 rounded-md font-semibold">+ Add date</button>
            {(f.rotaDates||[]).slice().sort().map(d => (
              <span key={d} className="inline-flex items-center gap-1 bg-indigo-50 border border-indigo-200 text-indigo-700 text-xs px-2 py-1 rounded-full">{shortDay(d)}
                <button type="button" onClick={()=>setF({...f,rotaDates:f.rotaDates.filter(x=>x!==d)})} className="font-bold text-indigo-400 hover:text-indigo-700">×</button></span>
            ))}
          </div>
        </div>
      ) : (<>
        <label className={lbl}>Start date *<input type="date" value={f.startDate||""} onChange={e=>setF({...f,startDate:e.target.value})} className={ic}/></label>
        {f.frequency === "custom (weeks)"
          ? <label className={lbl}>Number of weeks *<input type="number" min="1" value={f.customWeeks||""} onChange={e=>setF({...f,customWeeks:e.target.value})} className={ic}/></label>
          : <label className={lbl}>End date <span className="normal-case tracking-normal font-normal text-slate-400">(else a year)</span><input type="date" value={f.endDate||""} onChange={e=>setF({...f,endDate:e.target.value})} className={ic}/></label>}
      </>)}
      {curArea && !selB && <div className={full + " text-[11px] text-amber-700"}>{curArea.name} isn't in the {bYears.join(" or ")} budget — add it in Finance → Budgets.</div>}
      {selB && curArea && (() => { const cost = selL ? lineCost(selL) : budgetCost(selB), mine = parseFloat(f.amount) || 0, left = cost - got - mine;
          const w = x => Math.max(0, Math.min(100, cost ? x * 100 / cost : 0)) + "%";
          const cell = (t, v, c, bg) => <div className={"rounded-md px-2 py-1.5 " + (bg || "bg-slate-50")}><div className="text-[10px] text-slate-500">{t}</div><div className={"text-sm font-black " + c}>{v}</div></div>;
          return (
          <div className={full + " border border-slate-200 rounded-lg p-3 space-y-2"}>
            <div className="text-xs font-bold text-slate-700">📒 {selB.year} budget <span className="font-normal text-slate-400">· {budgetLabel(selB)}{selL ? " → " + lineName(selL) : ""}</span></div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              {cell("Budgeted", gbp0(cost), "text-slate-800")}
              {cell("Covered by others", gbp0(got), "text-emerald-700")}
              {cell("This sponsorship", gbp0(mine), "text-indigo-700")}
              {cell(left > 0 ? "Left to cover" : left < 0 ? "Over budget" : "Fully covered", <>{gbp0(Math.abs(left))}{cost ? <span className="text-[11px] font-bold"> ({Math.round(Math.abs(left) * 100 / cost)}%)</span> : null}</>, left > 0 ? "text-red-600" : "text-emerald-700", left > 0 ? "bg-red-50" : "bg-emerald-50")}
            </div>
            <div className="h-1.5 bg-slate-100 rounded-full overflow-hidden flex"><div className="bg-emerald-500" style={{ width: w(got) }}/><div className="bg-indigo-400" style={{ width: w(Math.min(mine, Math.max(0, cost - got))) }}/></div>
          </div>); })()}
      {already.length > 0 && <div className={full + " text-xs text-slate-600"}><span className="font-semibold">Already sponsoring {curArea.name}:</span> {already.map(d => { const d0 = ((d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).slice().sort())[0]; return d.donor + (d0 ? " (" + shortDay(d0) + ")" : ""); }).join(", ")}</div>}
      </div>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl shadow-sm">
      {head(2, "Sponsor")}
      <div className={grid}>
      <label className={lbl + " sm:col-span-2"}>Donor name *<input value={f.donor} list="sp-donors" autoComplete="off"
          onChange={e=>{ const v = e.target.value, d = donors.find(x => x.name.toLowerCase() === v.trim().toLowerCase());
            setF(d ? { ...f, donor:v, contact: f.contact || d.contact || "", email: f.email || d.email || "", gothram: f.gothram || d.gothram || "", nakshatram: f.nakshatram || d.nakshatram || "",
              family: cleanFamily(f.family).length ? f.family : (d.family || []),
              ...(!f.giftAid && d.giftAid ? { giftAid: true, gaHouse: d.gaHouse || "", gaPostcode: d.gaPostcode || "" } : {}) } : { ...f, donor:v }); }}
          placeholder="Start typing, or a new name" className={ic}/>
        <datalist id="sp-donors">{donors.map(d => <option key={d.name} value={d.name}/>)}</datalist>
        {f.donor.trim() && !donors.some(x => x.name.toLowerCase() === f.donor.trim().toLowerCase()) && <span className="block mt-1 text-[11px] font-normal normal-case tracking-normal text-emerald-700">New donor — added to the list when saved</span>}</label>
      <label className={lbl}>Phone<input value={f.contact||""} onChange={e=>setF({...f,contact:e.target.value})} inputMode="tel" className={ic}/></label>
      <label className={lbl}>Email<input value={f.email||""} onChange={e=>setF({...f,email:e.target.value})} inputMode="email" className={ic}/></label>
      <label className={lbl}>Gothram<input value={f.gothram||""} onChange={e=>setF({...f,gothram:e.target.value})} placeholder="For the Sankalpam" className={ic}/></label>
      <label className={lbl}>Nakshatram<input value={f.nakshatram||""} onChange={e=>setF({...f,nakshatram:e.target.value})} placeholder="For the Sankalpam" className={ic}/></label>
      <label className={lbl + " sm:col-span-2"}>Notes<input value={f.notes||""} onChange={e=>setF({...f,notes:e.target.value})} className={ic}/></label>
      <div className={full}><div className={lbl + " mb-1"}>Family for the Sankalpam</div>
        <div className="lg:max-w-xl"><FamilyRows family={f.family || []} onChange={v => setF({ ...f, family: v })} ic={icRow}/></div>
        <label className="mt-2 flex items-center gap-2 text-xs text-slate-600 cursor-pointer">
          <input type="checkbox" checked={f.keepDetails !== false} onChange={e => setF({ ...f, keepDetails: e.target.checked })} className="w-4 h-4 accent-indigo-600"/>
          Keep these Sankalpam details for future (untick for this sponsorship only)</label></div>
      </div>
      </div>
      <SponsorPayment f={f} setF={setF} canConfirm={canConfirm} userName={userName} org={org}/>
      <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-2">
        <button onClick={onCancel} className="sm:w-auto px-5 bg-white border border-slate-300 text-slate-600 hover:bg-slate-50 rounded-md py-2 text-sm font-medium">Cancel</button>
        {!initial.id && <button onClick={() => save(true)} className="sm:w-auto px-5 bg-white border border-indigo-300 text-indigo-700 hover:bg-indigo-50 rounded-md py-2 text-sm font-bold">Save &amp; add another{curArea ? " for " + curArea.name : ""}</button>}
        <button onClick={() => save(false)} className="sm:w-auto px-6 bg-indigo-600 hover:bg-indigo-700 text-white rounded-md py-2 text-sm font-bold">{initial.id ? "Save changes" : "Add sponsorship"}</button>
      </div>
    </div>
  );
}
''' + s[r1:]
open(p, "w").write(s)
print("ok")
