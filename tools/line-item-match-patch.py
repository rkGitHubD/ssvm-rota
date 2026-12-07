# A budget line is an item's line when it's tied to it, or (imported lines) its name contains the item's name,
# e.g. "Honey — 1 bottle each week" is Honey: not offered again in + Add item, shows the item, and the
# item's sponsorships count against it.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''const lineName = l => l.label || l.cat;''', '''const lineName = l => l.label || l.cat;
// The sponsorable item a budget line is for: the one it's tied to, else the (longest-named) item whose name's words are all in the line's name
const nameWords = n => String(n || "").toLowerCase().split(/[^a-z0-9]+/).filter(w => w.length >= 3);
function lineItemOf(items, l) {
  if (l.itemId) return (items || []).find(x => x.id === l.itemId) || null;
  const t = String(l.label || "").toLowerCase(), tw = new Set(nameWords(t));
  return (items || []).filter(x => !x.serviceId && nameWords(x.name).length && nameWords(x.name).every(w => tw.has(w) || tw.has(w + "s") || tw.has(w.replace(/s$/, ""))))
    .sort((a, b) => b.name.length - a.name.length)[0] || null;
}''')
# budgetFunding: unlinked sponsorships → the item's line, also by name
sub('''        .map(x => ({ x, l: (x.lines || []).find(l => l.itemId === r.areaId) })).find(z => z.l);''',
    '''        .map(x => ({ x, l: (x.lines || []).find(l => { const it = lineItemOf(sponsorships, l); return it && it.id === r.areaId; }) })).find(z => z.l);''')
# budget screen
sub('''  const inBudget = x => lines.some(l => l.itemId === x.id || lineName(l).trim().toLowerCase() === x.name.trim().toLowerCase());''',
    '''  const inBudget = x => lines.some(l => { const it = lineItemOf(items, l); return (it && it.id === x.id) || lineName(l).trim().toLowerCase() === x.name.trim().toLowerCase(); });''')
sub('''  const saveLines = () => { upBudgets(budgets.map(x => x.id === b.id ? { ...x, lines: draft } : x));''',
    '''  const saveLines = () => { upBudgets(budgets.map(x => x.id === b.id ? { ...x, lines: draft.map(l => { const it = lineItemOf(items, l); return it && !l.itemId ? { ...l, itemId: it.id } : l; }) } : x));''')
sub('''<td className="py-1.5 pr-1"><div className="font-semibold text-slate-800 text-[13px]">{lineName(l)}</div>''',
    '''<td className="py-1.5 pr-1"><div className="font-semibold text-slate-800 text-[13px]">{lineName(l)}</div>{(() => { const it = lineItemOf(items, l); return it && it.name.toLowerCase() !== lineName(l).toLowerCase() ? <div className="text-[10px] text-indigo-600">🤝 {it.name}</div> : null; })()}''')
open(p, "w").write(s)
print("ok")
