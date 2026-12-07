# Sponsorable items = budget items. The Sponsoring dropdown lists the lines of that year's budgets
# (choosing one sets the budget item too, so the separate Budget item box goes); older items with no
# budget line are under "Not in a budget". The bottom section lists budget lines; items are added in Budgets.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
HELP = '''// Sponsorable items are the budget lines: a line's short name ("Full fat milk — 4 pints" → "Full fat milk"),
// and the sponsorship item (area) that goes with a line — its name's words all appear in the line
const lineItemName = l => String(l.label || l.cat || "").split(" — ")[0].trim() || l.cat;
const itemWordsOf = n => String(n || "").toLowerCase().split(/[^a-z]+/).filter(w => w.length >= 3);
const areaForLine = (items, l) => { const t = ((l.label || "") + " " + l.cat).toLowerCase();
  return (items || []).find(a => !a.serviceId && itemWordsOf(a.name).length && itemWordsOf(a.name).every(w => t.includes(w))) || null; };
const lineForArea = (lines, a) => a && itemWordsOf(a.name).length ? (lines || []).find(({ l }) => itemWordsOf(a.name).every(w => ((l.label || "") + " " + l.cat).toLowerCase().includes(w))) || null : null;

function SponsorshipForm('''
sub('''function SponsorshipForm(''', HELP)
# Sponsoring dropdown = budget lines (+ items not in a budget)
sub('''      <label className={lbl}>Sponsoring *
        <select value={f.itemKey} onChange={e=>setF({...f,itemKey:e.target.value})} className={ic}>
          <option value="">Choose an item…</option>
          {choices.slice().sort((x, y) => x.name.localeCompare(y.name)).map(a => <option key={a.id} value={"a:"+a.id}>{a.name}</option>)}
        </select>
        {choices.length === 0 && <span className="text-[11px] font-normal text-amber-700">Add items first under “Items that can be sponsored” below</span>}</label>''',
'''      <label className={lbl + " sm:col-span-2"}>Sponsoring (budget item) *
        <select value={bSel && bSel !== "none" ? "L:" + bSel : (f.itemKey || "").startsWith("a:") ? f.itemKey : ""} onChange={e => { const v = e.target.value;
            if (v.startsWith("L:")) { const key = v.slice(2), b = budgets.find(x => x.id === key.split("|")[0]), l = b && (b.lines || []).find(x => x.id === key.split("|")[1]);
              const ar = l ? areaForLine(items, l) : null;
              setF({ ...f, bKey: key, itemKey: ar ? "a:" + ar.id : "l:" + key, newItem: ar ? "" : (l ? lineItemName(l) : "") }); }
            else setF({ ...f, itemKey: v, bKey: v ? "none" : "" }); }} className={ic}>
          <option value="">Choose a budget item…</option>
          {bOptions.map(b => <optgroup key={b.id} label={(b.kind === "yearly" ? "" : "★ ") + budgetLabel(b)}>
            {(b.lines || []).map(l => <option key={l.id} value={"L:" + b.id + "|" + l.id}>{lineName(l)} — {gbp0(lineCost(l))}</option>)}</optgroup>)}
          {looseItems.length > 0 && <optgroup label="Not in a budget">{looseItems.map(a => <option key={a.id} value={"a:" + a.id}>{a.name}</option>)}</optgroup>}
        </select>
        {!bOptions.some(b => (b.lines || []).length) && <span className="text-[11px] font-normal text-amber-700">No {bYear} budget items yet — add them in Finance → Budgets</span>}</label>''')
# drop the separate Budget item dropdown
a = s.index('''      <label className={lbl + " sm:col-span-2"}>Budget item *''')
b = s.index('''</label>
''', a) + len('''</label>
''')
s = s[:a] + s[b:]
# items with no budget line this year (older ones), for the "Not in a budget" group
sub('''  const already = curArea ? (curArea.donations || []).filter(d => d.id !== f.id) : [];''',
'''  const already = curArea ? (curArea.donations || []).filter(d => d.id !== f.id) : [];''')
sub('''  const selB = bSel && bSel !== "none" ?''', '''  const yearLines = bOptions.flatMap(b => (b.lines || []).map(l => ({ b, l })));
  const looseItems = choices.filter(a => !lineForArea(yearLines, a)).sort((x, y) => x.name.localeCompare(y.name));
  const selB = bSel && bSel !== "none" ?''')
sub('''    if (!f.itemKey) return showToast("Choose what is being sponsored","error");''', '''    if (!f.itemKey) return showToast("Choose the budget item being sponsored","error");''')
sub('''    if (!bSel && bOptions.length) return showToast("Choose the budget item this sponsorship goes against","error");''', '''''')
sub('''    if (f.itemKey === "new" && !f.newItem.trim()) return showToast("Type the new item's name","error");''', '''''')
# bottom section: budget lines are the items
a = s.index('''      {/* Items people can sponsor */}''')
b = s.index('''      </Foldable>''', a) + len('''      </Foldable>''')
s = s[:a] + '''      {/* Items people can sponsor = budget items */}
      {(() => { const yr = new Date().getFullYear(), yrs = [yr, yr + 1];
        const lines = budgets.filter(b => yrs.includes(b.year)).sort((a, b) => a.year - b.year).flatMap(b => (b.lines || []).map(l => ({ b, l })));
        const loose = items.filter(a => !a.serviceId && !lineForArea(lines, a));
        return (
      <Foldable icon="📋" title="Items that can be sponsored" note={lines.length ? "The items of the " + [...new Set(lines.map(x => x.b.year))].join(" and ") + " budgets" : "Add budget items in Finance → Budgets"}>
        <div className="space-y-3">
          <p className="text-xs text-slate-500">These are the budget items — add or change them in <b>Finance → Budgets</b>, so sponsorships and budgets always use the same items.</p>
          {[...new Set(lines.map(x => x.b.id))].map(bid => { const ls = lines.filter(x => x.b.id === bid), b = ls[0].b;
            return (
            <div key={bid}><div className="text-xs font-bold text-slate-600 mb-1">{(b.kind === "yearly" ? "" : "★ ") + budgetLabel(b)}</div>
              {ls.map(({ l }) => { const ar = areaForLine(items, l), n = ar ? (ar.donations || []).length : 0;
                return <div key={l.id} className="flex items-center gap-2 text-sm py-0.5"><span className="flex-1">{lineName(l)}</span>
                  <span className="text-xs text-slate-400">{gbp0(lineCost(l))} · {n} record{n !== 1 ? "s" : ""}</span></div>; })}
            </div>); })}
          {loose.length > 0 && <div><div className="text-xs font-bold text-slate-600 mb-1">Not in a budget</div>
            {loose.map(a => (
              <div key={a.id} className="flex items-center gap-2 text-sm py-0.5">
                <span className="flex-1">{a.name} <span className="text-xs text-slate-400">({(a.donations||[]).length} record{(a.donations||[]).length!==1?"s":""})</span></span>
                <button onClick={()=>removeItem(a)} className="text-xs text-red-500" title="Only items with no records can be removed">Remove</button>
              </div>))}</div>}
        </div>
      </Foldable>); })()}''' + s[b:]
sub('''  const yearLines = bOptions.flatMap(b => (b.lines || []).map(l => ({ b, l })));''', '''  // dates moved into another year: the same item in that year's budget
  useEffect(() => { if (!bSel || bSel === "none") return; const b = budgets.find(x => x.id === bSel.split("|")[0]); if (!b || b.year === bYear) return;
    const l = (b.lines || []).find(x => x.id === bSel.split("|")[1]); if (!l) return;
    const nb = budgets.filter(x => x.year === bYear && x.kind === b.kind).flatMap(x => (x.lines || []).map(y => ({ x, y }))).find(({ y }) => lineName(y) === lineName(l));
    if (nb) setF(p => ({ ...p, bKey: nb.x.id + "|" + nb.y.id })); }, [bYear]);
  const yearLines = bOptions.flatMap(b => (b.lines || []).map(l => ({ b, l })));''')
open(p, "w").write(s)
print("ok")
