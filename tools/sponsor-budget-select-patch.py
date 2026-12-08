# Sponsorship form: "Counts towards budget" dropdown — every budget (sponsorship's years, or already linked)
# that has this item, or "Not linked". An item may be in many budgets; a budget still holds it once.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''  const bSel = bLine ? bLine.b.id + "|" + bLine.l.id : (initial.id && f.itemKey === initial.itemKey && initKey ? initKey : "none");''',
'''  // every budget line holding this item (the sponsorship's years, or one it's linked to): the user picks
  const bOpts = curArea ? budgets.filter(b => bYears.includes(b.year) || links.some(l => l.budgetId === b.id))
    .sort((a, b) => a.year - b.year || (a.kind === b.kind ? (a.date || "").localeCompare(b.date || "") : a.kind === "yearly" ? -1 : 1))
    .flatMap(b => (b.lines || []).filter(l => { const it = lineItemOf(items, l); return it && it.id === curArea.id; }).map(l => ({ b, l, key: b.id + "|" + l.id }))) : [];
  const autoKey = initial.id && f.itemKey === initial.itemKey && initKey ? initKey : bLine ? bLine.b.id + "|" + bLine.l.id : "none";
  const bSel = f.bKey && (f.bKey === "none" || bOpts.some(o => o.key === f.bKey)) ? f.bKey : autoKey;''')
sub('''        <select value={f.itemKey} onChange={e=>setF({...f,itemKey:e.target.value})} className={ic}>
          <option value="">Choose an item…</option>
          {choices.slice()''',
    '''        <select value={f.itemKey} onChange={e=>setF({...f,itemKey:e.target.value,bKey:""})} className={ic}>
          <option value="">Choose an item…</option>
          {choices.slice()''')
sub('''      {curArea && !selB && <div className={full + " text-[11px] text-amber-700"}>{curArea.name} isn't in the {bYears.join(" or ")} budget — add it in Finance → Budgets.</div>}''',
'''      {curArea && bOpts.length > 0 && <label className={lbl + " sm:col-span-2"}>Counts towards budget
        <select value={bSel} onChange={e=>setF({...f,bKey:e.target.value})} className={ic}>
          {bOpts.map(o => <option key={o.key} value={o.key}>{budgetLabel(o.b)} → {lineName(o.l)}</option>)}
          {bSel !== "none" && !bOpts.some(o => o.key === bSel) && <option value={bSel}>{selB ? budgetLabel(selB) : "Linked budget"}</option>}
          <option value="none">Not linked to a budget</option>
        </select></label>}
      {curArea && !bOpts.length && !selB && <div className={full + " text-[11px] text-amber-700"}>{curArea.name} isn't in a {bYears.join(" or ")} budget — add it in Finance → Budgets.</div>}''')
open(p, "w").write(s); print("ok")
