# Sponsorships screen: every section folds — All sponsorships and Item report become Foldable cards
# (closed to start), like "Items that can be sponsored"; the old Show/Hide button at the top goes.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
a = s.index('''          <button onClick={()=>setListOpen(!listOpen)} className={"text-xs font-bold px-3 py-2 rounded-xl " + (listOpen ?''')
b = s.index("\n", a)
s = s[:a] + s[b+1:]
sub('''          <button onClick={()=>setListOpen(!listOpen)} className="flex-1 min-w-[12rem] flex items-center gap-2 text-left">
            <h2 className="font-bold text-slate-800">🤝 Sponsorships and donations</h2>
            <span className="bg-slate-100 text-slate-600 text-xs font-semibold px-2 py-0.5 rounded-full">{records.length}</span>
          </button>''', '''          <div className="flex-1 min-w-[12rem] flex items-center gap-2">
            <h2 className="font-bold text-slate-800">🤝 Sponsorships and donations</h2>
            <span className="bg-slate-100 text-slate-600 text-xs font-semibold px-2 py-0.5 rounded-full">{records.length}</span>
          </div>''')
sub('''      {/* All records */}
      {listOpen && (<>
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">
        <div className="flex gap-2 flex-wrap items-center">
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider flex-1">All sponsorships ({records.length})</h3>''',
'''      {/* All records */}
      <Foldable icon="📜" title={"All sponsorships (" + records.length + ")"} note={records.filter(r => r.status === "Active").length + " active · " + records.filter(r => r.status === "Upcoming").length + " upcoming · " + records.filter(r => r.status === "Completed").length + " completed"}>
      <div className="space-y-3">
        <div className="flex gap-2 flex-wrap items-center">
          <span className="flex-1"/>''')
sub('''      </div>

      </>)}

      {/* Item-wise report */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">
        <div className="flex gap-2 flex-wrap items-center">
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider flex-1">📊 Item report</h3>''',
'''      </div>
      </Foldable>

      {/* Item-wise report */}
      <Foldable icon="📊" title="Item report" note="Sponsors, money and days for one item">
      <div className="space-y-3">
        <div className="flex gap-2 flex-wrap items-center">
          <span className="flex-1"/>''')
sub('''        </>)}
      </div>

      {/* Items people can sponsor */}''', '''        </>)}
      </div>
      </Foldable>

      {/* Items people can sponsor */}''')
open(p, "w").write(s)
print("ok")
