# Budget form: no category heading above each line, one "+ Add line" button instead of + Hall rent,
# + Running expenses …; line names everywhere are just the item / name (no "Pooja items — ").
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''              <label className={lbl + " col-span-12 sm:col-span-4"}>{l.cat}{items.length > 0 && (() => {''',
    '''              <label className={lbl + " col-span-12 sm:col-span-4"}>Item{items.length > 0 && (() => {''')
sub('''          {BUDGET_LINE_KINDS.map(k => <button key={k.cat} onClick={()=>addLine(k)} className="text-xs bg-indigo-100 hover:bg-indigo-200 text-indigo-700 px-2.5 py-1 rounded-lg font-semibold">+ {k.cat}</button>)}''',
    '''          <button onClick={()=>addLine({ cat:"Other", unit:"weeks" })} className="text-xs bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-1.5 rounded-lg font-bold">+ Add line</button>''')
sub('''const lineName = l => l.cat + (l.label ? " — " + l.label : "");''', '''const lineName = l => l.label || l.cat;''')
open(p, "w").write(s)
print("ok")
