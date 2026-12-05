# Sponsorships list: a "Budget" column (budget and line, with amount; "—" when not
# linked). Services: the budget line also shows under the name on phones.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)
sub('''<th className={th}>Item</th>''', '''<th className={th}>Item</th><th className={th}>Budget</th>''')
sub('''                    <td className="px-2 py-2">{r.item}{budgetNames(r).length > 0 && <div className="text-xs text-indigo-500">📒 {budgetNames(r).join(", ")}</div>}</td>''',
'''                    <td className="px-2 py-2">{r.item}</td>
                    <td className="px-2 py-2 text-xs">{(r.budgetLinks || []).length === 0 ? <span className="text-slate-300">—</span>
                      : (r.budgetLinks || []).map((l, i) => { const b = budgets.find(x => x.id === l.budgetId); if (!b) return null;
                          const ln = (b.lines || []).find(x => x.id === l.lineId);
                          return <div key={i} className="text-indigo-700 whitespace-nowrap">📒 {budgetLabel(b)} <span className="text-slate-500">→ {ln ? lineName(ln) : "Whole budget"} · £{parseFloat(l.amount || 0).toFixed(2)}</span></div>; })}</td>''')
sub('''<table className="w-full text-sm min-w-[780px]">''', '''<table className="w-full text-sm min-w-[900px]">''')
ms = s.index("function MDServices("); me = s.index("\n}\n", ms) + 3
seg = s[ms:me]
a = '''                  <td className="px-4 py-2.5 font-semibold text-slate-800">{sv.name}</td>'''
assert seg.count(a) == 1
seg = seg.replace(a, '''                  <td className="px-4 py-2.5 font-semibold text-slate-800">{sv.name}
                    <div className="md:hidden text-[11px] font-normal">{serviceBudgetCat(sv) ? <span className="text-indigo-600">📒 {serviceBudgetCat(sv)}</span> : <span className="text-slate-400">📒 Not counted</span>}</div></td>''')
b2 = '''<td className="px-3 py-2"><input value={draft.name} onChange={e=>setDraft(p=>({...p,name:e.target.value}))}'''
assert seg.count(b2) == 1
i = seg.index(b2); j = seg.index("</td>", i)
seg = seg[:j] + '''
                    <div className="md:hidden mt-1"><select value={serviceBudgetCat(draft)} onChange={e=>setDraft(p=>({...p,budgetCat:e.target.value}))} className="border border-slate-200 rounded-lg px-2 py-1 text-xs bg-white">
                      {BUDGET_LINE_KINDS.map(k => <option key={k.cat} value={k.cat}>📒 {k.cat}</option>)}<option value="">📒 Not counted</option></select></div>''' + seg[j:]
s = s[:ms] + seg + s[me:]
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
