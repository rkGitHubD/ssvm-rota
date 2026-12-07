# Sponsorable items have their own add/rename/remove (Items that can be sponsored). A budget line can be
# tied to one of them (Sponsorable item dropdown on the line). The sponsorship form: pick the item → its
# budget line (that year, else this/next year) gives budgeted, achieved and shortfall, and the sponsorship
# counts against it automatically. No Budget column in All sponsorships.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
# ── form: the item decides the budget line ──
sub('''    if (!bSel && bOptions.length) return showToast("Choose the budget item this sponsorship goes against","error");\n''', '')
sub('''  const bLine = iWords.length ? budgets.filter(b => b.year === bYear).flatMap(b => (b.lines || []).map(l => ({ b, l })))
    .find(({ l }) => iWords.every(w => ((l.label || "") + " " + l.cat).toLowerCase().includes(w))) : null;''',
'''  // the budget line tied to this item (or named after it): the dates' year, else this year then next
  const nowY = new Date().getFullYear();
  const bLine = curArea ? (dates.length ? [bYear] : [nowY, nowY + 1]).map(y => {
      const c = budgets.filter(b => b.year === y).sort((a, b) => (a.kind === "yearly" ? -1 : 1) - (b.kind === "yearly" ? -1 : 1)).flatMap(b => (b.lines || []).map(l => ({ b, l })));
      return c.find(({ l }) => l.itemId === curArea.id) || (iWords.length ? c.find(({ l }) => !l.itemId && iWords.every(w => ((l.label || "") + " " + l.cat).toLowerCase().includes(w))) : null);
    }).find(Boolean) || null : null;''')
sub('''  const bSel = f.bKey !== undefined ? f.bKey : initKey || (initial.id ? "" : bLine ? bLine.b.id + "|" + bLine.l.id : "");''',
    '''  const bSel = bLine ? bLine.b.id + "|" + bLine.l.id : (initial.id && f.itemKey === initial.itemKey && initKey ? initKey : "none");''')
# Budget item dropdown → gone; note when the item has no budget line
a = s.index('''      <label className={lbl + " sm:col-span-2"}>Budget item *''')
b = s.index('''</label>
''', a) + len('''</label>
''')
s = s[:a] + '''      {curArea && !selB && <div className="sm:col-span-2 text-[11px] text-slate-500">{curArea.name} isn't in the {dates.length ? bYear : nowY + " or " + (nowY + 1)} budget — tie a budget line to it in Finance → Budgets to see budgeted and achieved.</div>}
''' + s[b:]
sub('''      <label className={lbl}>Sponsoring *
        <select''', '''      <label className={lbl}>Sponsoring item *
        <select''')
# ── bottom section: add, rename, remove ──
sub('''              <span className="flex-1">{a.name} <span className="text-xs text-slate-400">({(a.donations||[]).length} record{(a.donations||[]).length!==1?"s":""})</span></span>
              <button onClick={()=>removeItem(a)} className="text-xs text-red-500" title="Only items with no records can be removed">Remove</button>''',
'''              {renId === a.id
                ? <><input value={renTo} onChange={e=>setRenTo(e.target.value)} className={ic+" flex-1"} autoFocus/>
                    <button onClick={()=>renameItem(a)} className="text-xs bg-indigo-600 text-white px-2.5 py-1.5 rounded-lg font-bold">Save</button>
                    <button onClick={()=>setRenId(null)} className="text-xs text-slate-500">Cancel</button></>
                : <><span className="flex-1">{a.name} <span className="text-xs text-slate-400">({(a.donations||[]).length} record{(a.donations||[]).length!==1?"s":""})</span></span>
                    <button onClick={()=>{ setRenId(a.id); setRenTo(a.name); }} className="text-xs text-indigo-600">Rename</button>
                    <button onClick={()=>removeItem(a)} className="text-xs text-red-500" title="Only items with no records can be removed">Remove</button></>}''')
sub('''          {items.map(a => (
            <div key={a.id} className="flex items-center gap-2 text-sm">''', '''          {items.filter(a => !a.serviceId).map(a => (
            <div key={a.id} className="flex items-center gap-2 text-sm">''')
sub('''<Foldable icon="📋" title="Items that can be sponsored" note={items.length ? items.map(a=>a.name).join(" · ") : "None yet"}>''',
    '''<Foldable icon="📋" title="Items that can be sponsored" note={items.filter(a => !a.serviceId).length ? items.filter(a => !a.serviceId).map(a=>a.name).join(" · ") : "None yet"}>''')
sub('''  const removeItem = a =>''', '''  const [renId, setRenId] = useState(null), [renTo, setRenTo] = useState("");
  const renameItem = a => { const n = renTo.trim(); if (!n) return showToast("Enter the item's name","error");
    if (items.some(x => x.id !== a.id && x.name.toLowerCase() === n.toLowerCase())) return showToast("That item already exists","error");
    upSponsorships(items.map(x => x.id === a.id ? { ...x, name: n } : x)); setRenId(null); showToast("Renamed to " + n); };
  const removeItem = a =>''')
# ── All sponsorships: no Budget column ──
sub('''<th className={th}>Item</th><th className={th}>Budget</th>''', '''<th className={th}>Item</th>''')
a = s.index('''                    <td className="px-2 py-2 text-xs">{(r.budgetLinks || []).length === 0 ? <span className="text-slate-300">—</span>''')
b = s.index('''</td>
''', a) + len('''</td>
''')
s = s[:a] + s[b:]
# ── budget lines: tie to a sponsorable item ──
sub('''function BudgetForm({ initial, budgets, specials = [], onSave, onCancel, showToast }) {''',
    '''function BudgetForm({ initial, budgets, specials = [], onSave, onCancel, showToast, items = [] }) {''')
sub('''              <label className={lbl + " col-span-12 sm:col-span-4"}>{l.cat}<input value={l.label} onChange={e=>setLine(l.id, "label", e.target.value)}''',
    '''              {items.length > 0 && <label className={lbl + " col-span-12 flex items-center gap-2"}>🤝 Sponsorable item
                <select value={l.itemId || ""} onChange={e => { const it = items.find(x => x.id === e.target.value);
                    setF(p => ({ ...p, lines: p.lines.map(x => x.id === l.id ? { ...x, itemId: e.target.value, label: x.label || (it ? it.name : "") } : x) })); }}
                  className="flex-1 border border-slate-200 rounded-lg px-2 py-1 text-xs bg-white font-normal">
                  <option value="">— not sponsorable —</option>
                  {items.map(x => <option key={x.id} value={x.id}>{x.name}</option>)}</select></label>}
              <label className={lbl + " col-span-12 sm:col-span-4"}>{l.cat}<input value={l.label} onChange={e=>setLine(l.id, "label", e.target.value)}''')
sub('''      {form && <BudgetForm key={form.id || "new"} initial={form} budgets={budgets} specials={specials}''',
    '''      {form && <BudgetForm key={form.id || "new"} initial={form} budgets={budgets} specials={specials} items={sponsorships.filter(a => !a.serviceId).slice().sort((a, b) => a.name.localeCompare(b.name))}''')
open(p, "w").write(s)
print("ok")
