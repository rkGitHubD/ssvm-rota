# Sponsorable items carry a category (Pooja items, Running expenses, Hall rent, Priest, Other) for reporting;
# chosen when adding an item and changeable in the list. A budget line picked for an item takes its category.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''    upSponsorships([...items, { id:uid(), name:n, notes:"", donations:[] }]); setNewItem(""); showToast(n+" added"); };''',
    '''    upSponsorships([...items, { id:uid(), name:n, cat:newCat, notes:"", donations:[] }]); setNewItem(""); showToast(n+" added"); };
  const [newCat, setNewCat] = useState("Pooja items");
  const setItemCat = (a, c) => upSponsorships(items.map(x => x.id === a.id ? { ...x, cat: c } : x));''')
sub('''            <button onClick={()=>addItem(newItem)} className="text-sm''', '''            <select value={newCat} onChange={e=>setNewCat(e.target.value)} className={ic}>{BUDGET_LINE_KINDS.map(k => <option key={k.cat} value={k.cat}>{k.cat}</option>)}</select>
            <button onClick={()=>addItem(newItem)} className="text-sm''')
sub('''                    <button onClick={()=>{ setRenId(a.id); setRenTo(a.name); }} className="text-xs text-indigo-600">Rename</button>''',
    '''                    <select value={a.cat || "Pooja items"} onChange={e=>setItemCat(a, e.target.value)} className="border border-slate-200 rounded-lg px-1.5 py-1 text-xs bg-white" title="Category, for reports">{BUDGET_LINE_KINDS.map(k => <option key={k.cat} value={k.cat}>{k.cat}</option>)}</select>
                    <button onClick={()=>{ setRenId(a.id); setRenTo(a.name); }} className="text-xs text-indigo-600">Rename</button>''')
# budget line takes the item's category
sub('''(it ? { ...x, itemId: it.id, label: it.name, other: false } :''', '''(it ? { ...x, itemId: it.id, label: it.name, other: false, cat: it.cat || "Pooja items", unit: x.unit || lineKind({ cat: it.cat || "Pooja items" }).unit } :''')
sub('''    const lines = f.lines.map(l => { const it = itemOfLine(l); return it ? { ...l, itemId: it.id, label: l.label || it.name } : l; })''',
    '''    const lines = f.lines.map(l => { const it = itemOfLine(l); return it ? { ...l, itemId: it.id, label: l.label || it.name, cat: it.cat || l.cat } : l; })''')
open(p, "w").write(s)
print("ok")
