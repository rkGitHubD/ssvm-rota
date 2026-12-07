# Budget lines are picked from the sponsorable items (or "Other" for non-sponsorable costs); the sponsorship
# form shows the item's budget: budgeted, already covered by other sponsors, this sponsorship, left to cover.
# Revenue streams panel: no "Counts towards" dropdowns.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
# ── budget form: the line's name is the item ──
a = s.index('''              {items.length > 0 && <label className={lbl + " col-span-12 flex items-center gap-2"}>🤝 Sponsorable item''')
b = s.index('''              <label className={lbl + " col-span-12 sm:col-span-4"}>{l.cat}<input value={l.label}''', a)
s = s[:a] + s[b:]
sub('''              <label className={lbl + " col-span-12 sm:col-span-4"}>{l.cat}<input value={l.label} onChange={e=>setLine(l.id, "label", e.target.value)}''',
'''              <label className={lbl + " col-span-12 sm:col-span-4"}>{l.cat}{items.length > 0 && (() => { const mi = itemOfLine(l);
                  return <select value={mi ? mi.id : l.label || l.other ? "__other" : ""} onChange={e => { const v = e.target.value, it = items.find(x => x.id === v);
                      setF(p => ({ ...p, lines: p.lines.map(x => x.id === l.id ? (it ? { ...x, itemId: it.id, label: it.name, other: false } : { ...x, itemId: "", other: v === "__other", label: v === "__other" ? x.label : "" }) : x) })); }}
                    className={ic + " mb-1"}>
                    <option value="">Choose the item…</option>
                    {items.map(x => <option key={x.id} value={x.id}>🤝 {x.name}</option>)}
                    <option value="__other">Other (not a sponsorable item)…</option></select>; })()}
                {(!items.length || !itemOfLine(l)) && (l.label || l.other || !items.length) && <input value={l.label} onChange={e=>setLine(l.id, "label", e.target.value)}''')
sub('''  const total = budgetCost(f);
  return (
    <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-4 space-y-3">''',
'''  const total = budgetCost(f);
  // the sponsorable item a line is for: its item, or one whose name is in the line's name
  const itemOfLine = l => items.find(x => x.id === l.itemId) || (!l.itemId && !l.other ? items.find(x => { const w = String(x.name).toLowerCase().split(/[^a-z]+/).filter(t => t.length >= 3);
    return w.length && w.every(t => String(l.label || "").toLowerCase().includes(t)); }) : null) || null;
  return (
    <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-4 space-y-3">''')
# the input that follows needs closing as a conditional: find the end of that input (its className then "/>") and add "}"
i = s.index('''{(!items.length || !itemOfLine(l)) && (l.label || l.other || !items.length) && <input value={l.label}''')
j = s.index("/>", i) + 2
s = s[:j] + "}" + s[j:]
sub('''    const lines = f.lines.filter(l => l.label.trim() || lineCost(l) > 0);''',
    '''    const lines = f.lines.map(l => { const it = itemOfLine(l); return it ? { ...l, itemId: it.id, label: l.label || it.name } : l; })
      .filter(l => (l.label || "").trim() || lineCost(l) > 0);''')
# ── sponsorship form box ──
a = s.index('''      {selB && (true ? (() => { const cost = selL ? lineCost(selL) : budgetCost(selB),''')
b = s.index('''        : null)}''', a) + len('''        : null)}''')
s = s[:a] + '''      {selB && curArea && (() => { const cost = selL ? lineCost(selL) : budgetCost(selB), mine = parseFloat(f.amount) || 0, left = cost - got - mine;
          const w = x => Math.max(0, Math.min(100, cost ? x * 100 / cost : 0)) + "%";
          return (
          <div className="sm:col-span-2 bg-white border border-indigo-100 rounded-lg p-3 space-y-2">
            <div className="text-xs font-bold text-slate-700">📒 {curArea.name} · {selB.year} budget <span className="font-normal text-slate-400">({budgetLabel(selB)}{selL ? " → " + lineName(selL) : ""})</span></div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-center">
              <div className="bg-slate-50 rounded-lg p-1.5"><div className="text-[10px] text-slate-500">Budgeted</div><div className="text-sm font-black text-slate-800">{gbp0(cost)}</div></div>
              <div className="bg-slate-50 rounded-lg p-1.5"><div className="text-[10px] text-slate-500">Covered by others</div><div className="text-sm font-black text-emerald-700">{gbp0(got)}</div></div>
              <div className="bg-slate-50 rounded-lg p-1.5"><div className="text-[10px] text-slate-500">This sponsorship</div><div className="text-sm font-black text-indigo-700">{gbp0(mine)}</div></div>
              <div className={"rounded-lg p-1.5 " + (left > 0 ? "bg-red-50" : "bg-emerald-50")}><div className="text-[10px] text-slate-500">{left > 0 ? "Left to cover" : left < 0 ? "Over budget" : "Fully covered"}</div>
                <div className={"text-sm font-black " + (left > 0 ? "text-red-600" : "text-emerald-700")}>{gbp0(Math.abs(left))}{cost ? <span className="text-[11px] font-bold"> ({Math.round(Math.abs(left) * 100 / cost)}%)</span> : null}</div></div>
            </div>
            <div className="h-2 bg-slate-100 rounded-full overflow-hidden flex"><div className="bg-emerald-500" style={{ width: w(got) }}/><div className="bg-indigo-400" style={{ width: w(Math.min(mine, Math.max(0, cost - got))) }}/></div>
          </div>); })()}''' + s[b:]
# ── revenue streams: no Counts towards ──
a = s.index('''              <label className="block text-[11px] font-semibold text-slate-500">Counts towards''')
b = s.index('''              <div className="text-[10px] text-slate-400">{s.key === "occasion"''', a)
s = s[:a] + s[b:]
a = s.index('''              <div className="text-[10px] text-slate-400">{s.key === "occasion"''')
b = s.index("\n", a)
s = s[:a] + '''              <div className="text-[10px] text-slate-400">From: {s.where}</div>''' + s[b:]
sub('''          <div className="text-xs text-slate-500">Where the money comes from, and the line of the {year} yearly budget it counts towards.</div>''',
    '''          <div className="text-xs text-slate-500">Where the money comes from in {year}.</div>''')
open(p, "w").write(s)
print("ok")
