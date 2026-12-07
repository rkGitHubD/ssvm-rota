# Sponsorship form: a required "Budget item" dropdown in the top section (every line of that year's budgets,
# pre-picked when a line has the item's name; "Not in a budget" is an explicit choice). The whole amount
# counts against the chosen line. The budget box shows that line: budgeted, achieved, shortfall.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
# validation + save use the chosen budget item
sub('''    if (links.some(l => !(parseFloat(l.amount) > 0))) return showToast("Enter how much counts towards each budget ticked","error");
    if (linked > parseFloat(f.amount) + 0.005) return showToast("The budget amounts add up to more than was paid","error");
    onSave({ ...f, family: cleanFamily(f.family), amount: parseFloat(f.amount).toFixed(2), rotaDates: dates, budgetLinks: links.map(l => ({ budgetId: l.budgetId, ...(l.lineId ? { lineId: l.lineId } : {}), amount: parseFloat(l.amount).toFixed(2) })) }, again);''',
'''    if (!bSel && bOptions.length) return showToast("Choose the budget item this sponsorship goes against","error");
    const amt = parseFloat(f.amount).toFixed(2);
    const outLinks = bSel === initKey && links.length > 1 ? links      // an older split between budgets stays as it was
      : bSel && bSel !== "none" ? [{ budgetId: bSel.split("|")[0], ...(bSel.split("|")[1] ? { lineId: bSel.split("|")[1] } : {}), amount: amt }] : [];
    const { bKey, ...rest } = f;
    onSave({ ...rest, family: cleanFamily(f.family), amount: amt, rotaDates: dates, budgetLinks: outLinks.map(l => ({ budgetId: l.budgetId, ...(l.lineId ? { lineId: l.lineId } : {}), amount: parseFloat(l.amount).toFixed(2) })) }, again);''')
# chosen line + achieved figures
sub('''  const firstOf = d => ((d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).slice().sort())[0] || d.startDate || "";
  const got = already.filter(d => String(firstOf(d)).slice(0, 4) === String(bYear)).reduce((t, d) => t + (parseFloat(d.amount) || 0), 0);''',
'''  const firstOf = d => ((d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).slice().sort())[0] || d.startDate || "";
  // Budget item: "budgetId|lineId", or "none"; until chosen, the line named after the item
  const initKey = links.length ? links[0].budgetId + "|" + (links[0].lineId || "") : "";
  const bOptions = budgets.filter(b => b.year === bYear || links.some(l => l.budgetId === b.id))
    .sort((a, b) => a.year - b.year || (a.kind === b.kind ? (a.date || "").localeCompare(b.date || "") : a.kind === "yearly" ? -1 : 1));
  const bSel = f.bKey !== undefined ? f.bKey : initKey || (initial.id ? "" : bLine ? bLine.b.id + "|" + bLine.l.id : "");
  const selB = bSel && bSel !== "none" ? budgets.find(b => b.id === bSel.split("|")[0]) : null;
  const selL = selB ? (selB.lines || []).find(l => l.id === bSel.split("|")[1]) : null;
  // achieved on that line: sponsorships linked to it, plus this item's unlinked sponsorships, in its year
  const got = selB ? items.flatMap(a => (a.donations || []).map(d => ({ a, d }))).filter(({ d }) => d.id !== f.id && String(firstOf(d)).slice(0, 4) === String(selB.year))
    .reduce((t, { a, d }) => { const l = (d.budgetLinks || []).find(x => x.budgetId === selB.id && (x.lineId || "") === (selL ? selL.id : ""));
      if (l) return t + (parseFloat(l.amount) || 0);
      return !(d.budgetLinks || []).length && curArea && a.id === curArea.id ? t + (parseFloat(d.amount) || 0) : t; }, 0) : 0;''')
# dropdown right after Amount
sub('''      <label className={lbl}>Amount paid £ *<input type="number" min="0" step="0.01" value={f.amount} onChange={e=>setF({...f,amount:e.target.value})} placeholder="e.g. 51.00" className={ic}/></label>
''', '''      <label className={lbl}>Amount paid £ *<input type="number" min="0" step="0.01" value={f.amount} onChange={e=>setF({...f,amount:e.target.value})} placeholder="e.g. 51.00" className={ic}/></label>
      <label className={lbl + " sm:col-span-2"}>Budget item *
        <select value={bSel} onChange={e => setF({ ...f, bKey: e.target.value })} className={ic + (bOptions.length && !bSel ? " border-amber-400" : "")}>
          <option value="">{bOptions.length ? "Choose the budget item…" : "No " + bYear + " budget yet"}</option>
          {bOptions.map(b => <optgroup key={b.id} label={(b.kind === "yearly" ? "" : "★ ") + budgetLabel(b)}>
            {(b.lines || []).length ? b.lines.map(l => <option key={l.id} value={b.id + "|" + l.id}>{lineName(l)} — {gbp0(lineCost(l))}</option>)
              : <option value={b.id + "|"}>Whole budget — {gbp0(budgetCost(b))}</option>}</optgroup>)}
          <option value="none">Not in a budget</option>
        </select>
        {bSel === initKey && links.length > 1 && <span className="text-[11px] font-normal text-slate-500">Split between {links.length} budgets as saved before — choose one item to replace the split</span>}</label>
''')
# remove the old tick-box budget block
a = s.index('''      {budgetChoices.length > 0 && (
        <div className="sm:col-span-2 bg-white border border-indigo-100 rounded-lg p-2 space-y-1">''')
b = s.index('''        </div>
      )}''', a) + len('''        </div>
      )}''')
s = s[:a] + s[b+1:]
# budget box follows the chosen line
sub('''      {curArea && (bLine ? (() => { const cost = lineCost(bLine.l),''', '''      {selB && (true ? (() => { const cost = selL ? lineCost(selL) : budgetCost(selB),''')
sub('''            <div className="text-xs font-bold text-slate-700">📒 {curArea.name} budget {bYear} <span className="font-normal text-slate-400">· {budgetLabel(bLine.b)} → {lineName(bLine.l)}</span></div>''',
    '''            <div className="text-xs font-bold text-slate-700">📒 {selL ? lineName(selL) : "Whole budget"} <span className="font-normal text-slate-400">· {budgetLabel(selB)}</span></div>''')
sub('''        : <div className="sm:col-span-2 text-[11px] text-slate-400">No {bYear} budget line for {curArea.name} — add one in Finance → Budgets with “{curArea.name}” in its name to see budgeted and achieved here.</div>)}''',
    '''        : null)}''')
open(p, "w").write(s)
print("ok")
