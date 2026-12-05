# Donations towards a particular budget line.
# 1) Sponsorships: each ticked budget can be "Whole budget" or one of its lines
#    (budgetLinks:[{ budgetId, lineId?, amount }]).
# 2) Rota Sheets: a donation for a service on a closed sheet counts towards the
#    yearly budget of that year, on the first line of the service's budget
#    category (Services → "Budget": Running expenses by default; can be another
#    category or "Not counted"). General donations aren't counted.
# 3) Budget details: each line shows funded / short; "Received" lists sponsors
#    and Rota Sheet service donations with the line they went to.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)

# ── Funding model ──
sub('''// Every sponsorship amount that counts towards each budget
function budgetFunding(sponsorships = []) {
  const by = {};
  sponsorships.forEach(a => (a.donations || []).forEach(d => (d.budgetLinks || []).forEach(l => {
    const amt = parseFloat(l.amount) || 0;
    if (!amt) return;
    (by[l.budgetId] = by[l.budgetId] || { total:0, rows:[] });
    by[l.budgetId].total += amt;
    by[l.budgetId].rows.push({ donor:d.donor, item:a.name, amount:amt, first:(d.rotaDates || []).slice().sort()[0] || d.startDate || "" });
  })));
  return by;
}''', '''// Budget category a service's Rota Sheet donations count towards ("" = not counted)
const SERVICE_BUDGET_DEFAULT = "Running expenses";
const serviceBudgetCat = sv => sv && sv.budgetCat !== undefined ? sv.budgetCat : SERVICE_BUDGET_DEFAULT;
// Everything that counts towards each budget: sponsorships linked to it (whole budget
// or one line), and service donations on closed Rota Sheets (yearly budget of that
// year, the first line of the service's category). by[budgetId] = { total, rows, lines:{lineId: £} }
function budgetFunding(sponsorships = [], budgets = [], rotaSheets = [], sevas = []) {
  const by = {};
  const put = (budgetId, lineId, row) => {
    const f = by[budgetId] = by[budgetId] || { total:0, rows:[], lines:{} };
    f.total += row.amount; f.rows.push({ ...row, lineId: lineId || "" });
    if (lineId) f.lines[lineId] = (f.lines[lineId] || 0) + row.amount;
  };
  sponsorships.forEach(a => (a.donations || []).forEach(d => (d.budgetLinks || []).forEach(l => {
    const amt = parseFloat(l.amount) || 0;
    if (!amt) return;
    put(l.budgetId, l.lineId, { donor:d.donor, item:a.name, amount:amt, source:"Sponsorship", first:(d.rotaDates || []).slice().sort()[0] || d.startDate || "" });
  })));
  rotaSheets.filter(sh => sh.status === "closed").forEach(sh => ((sh.donationBook || {}).donors || []).forEach(dn => {
    if (!dn.serviceId) return;
    const amt = parseFloat(dn.amount) || 0; if (!amt) return;
    const cat = serviceBudgetCat(sevas.find(x => x.id === dn.serviceId)); if (!cat) return;
    const yr = parseInt(String(localDay(new Date(sh.date))).slice(0, 4));
    const b = budgets.find(x => x.kind === "yearly" && x.year === yr); if (!b) return;
    const line = (b.lines || []).find(l => l.cat === cat);
    put(b.id, line ? line.id : "", { donor:dn.name || "—", item:dn.purpose || "Service", amount:amt, source:"Rota Sheet", first: dn.date || localDay(new Date(sh.date)) });
  }));
  return by;
}
const lineName = l => l.cat + (l.label ? " — " + l.label : "");''')

# callers
sub('''  const funding = budgetFunding(sponsorships);
  const budgetCostT''', '''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas);
  const budgetCostT''')
sub('''                     generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[], fbQuestions=FB_BLANK }) {''',
    '''                     generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[], fbQuestions=FB_BLANK, sevas=[] }) {''')
a = s.index('{subTab==="Dashboard"    && <Dashboard '); b = s.index("/>}", a)
s = s[:a] + s[a:b] + " sevas={sevas}" + s[b:]
sub('''function BudgetsPanel({ budgets = [], upBudgets, sponsorships = [], upSponsorships, specials = [], rotaSheets = [], hundi = [], config = {}, showToast }) {''',
    '''function BudgetsPanel({ budgets = [], upBudgets, sponsorships = [], upSponsorships, specials = [], rotaSheets = [], hundi = [], config = {}, showToast, sevas = [] }) {''')
sub('''  const funding = budgetFunding(sponsorships);
  const list = budgets''', '''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas);
  const list = budgets''')
sub('''specials={specials} rotaSheets={rotaSheets} hundi={hundi} config={config} showToast={showToast}/>;''',
    '''specials={specials} rotaSheets={rotaSheets} hundi={hundi} config={config} showToast={showToast} sevas={sevas}/>;''')
sub('''function MDFinance({ rotaSheets=[], hundi=[], upHundi, showToast, generalOffers=[], budgets=[], upBudgets, sponsorships=[], upSponsorships, specials=[], config={} }) {''',
    '''function MDFinance({ rotaSheets=[], hundi=[], upHundi, showToast, generalOffers=[], budgets=[], upBudgets, sponsorships=[], upSponsorships, specials=[], config={}, sevas=[] }) {''')
sub('''upSponsorships={upSponsorships} specials={specials} config={config}/>''', '''upSponsorships={upSponsorships} specials={specials} config={config} sevas={sevas}/>''')
# "Other income": leave out Rota Sheet amounts already counted towards a budget
sub('''    + hundi.filter(h => yearOf(h.date)).reduce((t, h) => t + parseFloat(h.amount || 0), 0);
''', '''    + hundi.filter(h => yearOf(h.date)).reduce((t, h) => t + parseFloat(h.amount || 0), 0)
    - list.reduce((t, b) => t + ((funding[b.id] || {}).rows || []).filter(r => r.source === "Rota Sheet").reduce((x, r) => x + r.amount, 0), 0);
''')

# ── Budget details: per-line funded and a "Received" list ──
sub('''                    <table className="w-full text-xs"><thead><tr className="text-slate-500 border-b border-slate-100"><th className="text-left py-1">Cost</th><th className="text-right">Qty × rate</th><th className="text-right">£</th></tr></thead>
                      <tbody>{(b.lines || []).map(l => { const k = BUDGET_LINE_KINDS.find(x => x.cat === l.cat) || BUDGET_LINE_KINDS[3];
                        return <tr key={l.id} className="border-b border-slate-50"><td className="py-1">{l.cat}{l.label ? " — " + l.label : ""}</td><td className="text-right whitespace-nowrap">{(parseFloat(l.qty) || 0)} {unitOf(k, l.qty)} × {gbp2(parseFloat(l.rate) || 0)}</td><td className="text-right font-semibold">{gbp2(lineCost(l))}</td></tr>; })}</tbody></table>
                    <table className="w-full text-xs"><thead><tr className="text-slate-500 border-b border-slate-100"><th className="text-left py-1">Sponsored by</th><th className="text-left">Item</th><th className="text-right">£</th></tr></thead>
                      <tbody>{fd.rows.length === 0 ? <tr><td colSpan="3" className="py-1 text-slate-400">No sponsorships linked yet — link them from Temple Admin → Sponsorships.</td></tr>
                        : fd.rows.map((r, i) => <tr key={i} className="border-b border-slate-50"><td className="py-1">{r.donor}</td><td>{r.item}</td><td className="text-right font-semibold">{gbp2(r.amount)}</td></tr>)}</tbody></table>''',
'''                    <table className="w-full text-xs"><thead><tr className="text-slate-500 border-b border-slate-100"><th className="text-left py-1">Cost</th><th className="text-right">Qty × rate</th><th className="text-right">£</th><th className="text-right">Funded</th></tr></thead>
                      <tbody>{(b.lines || []).map(l => { const k = BUDGET_LINE_KINDS.find(x => x.cat === l.cat) || BUDGET_LINE_KINDS[3];
                        const lc = lineCost(l), lg = (fd.lines || {})[l.id] || 0;
                        return <tr key={l.id} className="border-b border-slate-50 align-top"><td className="py-1">{lineName(l)}</td><td className="text-right whitespace-nowrap">{(parseFloat(l.qty) || 0)} {unitOf(k, l.qty)} × {gbp2(parseFloat(l.rate) || 0)}</td><td className="text-right font-semibold">{gbp2(lc)}</td>
                          <td className="text-right whitespace-nowrap"><div className="font-semibold">{gbp2(lg)}</div><div className={"text-[10px] " + (lg >= lc ? "text-emerald-700" : "text-red-500")}>{gapText(lc, lg)}</div></td></tr>; })}
                        {(() => { const wh = fd.rows.filter(r => !r.lineId).reduce((t, r) => t + r.amount, 0);
                          return wh > 0 ? <tr className="text-slate-500"><td className="py-1 italic" colSpan="3">Towards the whole budget</td><td className="text-right font-semibold">{gbp2(wh)}</td></tr> : null; })()}</tbody></table>
                    <table className="w-full text-xs"><thead><tr className="text-slate-500 border-b border-slate-100"><th className="text-left py-1">Received from</th><th className="text-left">For</th><th className="text-right">£</th></tr></thead>
                      <tbody>{fd.rows.length === 0 ? <tr><td colSpan="3" className="py-1 text-slate-400">Nothing yet — link sponsorships from Temple Admin → Sponsorships; service donations on closed Rota Sheets count towards the yearly budget.</td></tr>
                        : fd.rows.map((r, i) => { const l = (b.lines || []).find(x => x.id === r.lineId);
                          return <tr key={i} className="border-b border-slate-50 align-top"><td className="py-1">{r.donor}<div className="text-[10px] text-slate-400">{r.source}{r.source === "Rota Sheet" && r.first ? " · " + shortDay(r.first) : ""}</div></td>
                            <td>{r.item}<div className="text-[10px] text-indigo-600">→ {l ? lineName(l) : "Whole budget"}</div></td><td className="text-right font-semibold">{gbp2(r.amount)}</td></tr>; })}</tbody></table>''')

# ── Sponsorship form: whole budget or a line ──
sub('''              {l && <span className="flex items-center gap-1 text-xs text-slate-500">£<input type="number" min="0" step="0.01" value={l.amount}
                onChange={e=>setF({ ...f, budgetLinks: links.map(x => x.budgetId === b.id ? { ...x, amount: e.target.value } : x) })} className="w-24 border border-slate-200 rounded-lg px-2 py-1 text-sm"/></span>}
            </div>); })}''',
'''              {l && <span className="flex items-center gap-1 text-xs text-slate-500">£<input type="number" min="0" step="0.01" value={l.amount}
                onChange={e=>setF({ ...f, budgetLinks: links.map(x => x.budgetId === b.id ? { ...x, amount: e.target.value } : x) })} className="w-24 border border-slate-200 rounded-lg px-2 py-1 text-sm"/></span>}
              {l && (b.lines || []).length > 0 && <select value={l.lineId || ""} onChange={e=>setF({ ...f, budgetLinks: links.map(x => x.budgetId === b.id ? { ...x, lineId: e.target.value } : x) })}
                className="basis-full sm:basis-auto ml-6 sm:ml-0 border border-slate-200 rounded-lg px-2 py-1 text-xs bg-white max-w-[14rem]">
                <option value="">Whole budget</option>
                {(b.lines || []).map(x => <option key={x.id} value={x.id}>{lineName(x)} ({gbp2(lineCost(x))})</option>)}
              </select>}
            </div>); })}''')
sub('''            <div key={b.id} className="flex items-center gap-2 text-sm">
              <label className="flex items-center gap-1.5 flex-1 min-w-0"><input type="checkbox" checked={!!l} onChange={()=>toggleLink(b)}/>''',
    '''            <div key={b.id} className="flex items-center gap-2 text-sm flex-wrap">
              <label className="flex items-center gap-1.5 flex-1 min-w-0"><input type="checkbox" checked={!!l} onChange={()=>toggleLink(b)}/>''')
sub('''budgetLinks: links.map(l => ({ budgetId: l.budgetId, amount: parseFloat(l.amount).toFixed(2) })) });''',
    '''budgetLinks: links.map(l => ({ budgetId: l.budgetId, ...(l.lineId ? { lineId: l.lineId } : {}), amount: parseFloat(l.amount).toFixed(2) })) });''')

# ── Services: budget category (changes limited to the MDServices function) ──
ms = s.index("function MDServices("); me = s.index("\n}\n", ms) + 3
whole, s = s, s[ms:me]
BUDGET_SEL = '''<select value={%s} onChange={e=>%s} className="border border-slate-200 rounded-lg px-2 py-1 text-xs bg-white">
                    {BUDGET_LINE_KINDS.map(k => <option key={k.cat} value={k.cat}>{k.cat}</option>)}<option value="">Not counted</option></select>'''
sub('''  const blank = () => ({ id: uid(), name: "", items: "", charge: "", notes: "" });''',
    '''  const blank = () => ({ id: uid(), name: "", items: "", charge: "", notes: "", budgetCat: SERVICE_BUDGET_DEFAULT });''')
sub('''          <p className="text-sm text-slate-500 mt-0.5">Services with pooja details and donation amounts. Appear as bookable options on each Rota Sheet.</p>''',
    '''          <p className="text-sm text-slate-500 mt-0.5">Services with pooja details and donation amounts. Appear as bookable options on each Rota Sheet. <b>Budget</b>: which line of the yearly budget a service's Rota Sheet donations count towards.</p>''')
sub('''              <input value={newRow.items} onChange={e=>setNewRow(p=>({...p,items:e.target.value}))} placeholder="Flowers, Camphor, Milk…" className="w-full border border-slate-200 rounded-xl px-3 py-2''',
    '''              <input value={newRow.items} onChange={e=>setNewRow(p=>({...p,items:e.target.value}))} placeholder="Flowers, Camphor, Milk…" className="w-full border border-slate-200 rounded-xl px-3 py-2''')
a = s.index('''placeholder="Flowers, Camphor, Milk…"'''); b = s.index("</div>", s.index("</div>", a) + 6) + 6  # end of the grid row of 3 fields
s = s[:b] + '''
          <label className="text-xs font-semibold text-slate-600 flex items-center gap-2">Budget line for Rota Sheet donations
            ''' + BUDGET_SEL % ("newRow.budgetCat", "setNewRow(p=>({...p,budgetCat:e.target.value}))") + '''</label>''' + s[b:]
sub('''              <th className="px-4 py-2.5 text-center font-bold text-slate-600">Donation</th>''',
    '''              <th className="px-4 py-2.5 text-center font-bold text-slate-600">Donation</th>
              <th className="px-4 py-2.5 text-left font-bold text-slate-600 hidden md:table-cell">Budget</th>''')
sub('''                  <td className="px-3 py-2"><div className="flex gap-1 justify-center">
                    <button onClick={saveEdit}''', '''                  <td className="px-3 py-2 hidden md:table-cell">''' + BUDGET_SEL % ("serviceBudgetCat(draft)", "setDraft(p=>({...p,budgetCat:e.target.value}))") + '''</td>
                  <td className="px-3 py-2"><div className="flex gap-1 justify-center">
                    <button onClick={saveEdit}''')
sub('''                  <td className="px-4 py-2.5 text-center font-bold text-emerald-700">£{sv.charge}</td>''',
    '''                  <td className="px-4 py-2.5 text-center font-bold text-emerald-700">£{sv.charge}</td>
                  <td className="px-4 py-2.5 text-xs hidden md:table-cell">{serviceBudgetCat(sv) ? <span className="text-indigo-700">{serviceBudgetCat(sv)}</span> : <span className="text-slate-400">Not counted</span>}</td>''')
s = whole[:ms] + s + whole[me:]
open(p, "w", encoding="utf-8").write(s)
print("patched", p)

# Wording: the panel now counts Rota Sheet service donations as well
s = open(p, encoding="utf-8").read()
for a, b in [('''A yearly budget for the temple and one for each festival. Link sponsorships to them to see what's covered and what's still needed.''',
              '''A yearly budget for the temple and one for each festival. Sponsorships can count towards a budget or one of its lines; service donations on closed Rota Sheets count towards the yearly budget (line set per service in Services).'''),
             ('''<div className="text-xs text-slate-500">Sponsored</div><div className="text-lg font-black text-indigo-700">{gbp2(got)}</div>''',
              '''<div className="text-xs text-slate-500">Received</div><div className="text-lg font-black text-indigo-700">{gbp2(got)}</div>''')]:
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
