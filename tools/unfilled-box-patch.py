# Bottom box: when every day has a Rota Lead but some aren't confirmed yet, say
# so (amber) instead of a plain green "all have a Rota Lead". Title "Rota cover".
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
R = [
('''<DashSection title="Unfilled · next 3 months">''', '''<DashSection title="Rota cover · next 3 months">'''),
('''          <div className="bg-emerald-50 border border-emerald-200 rounded-2xl px-4 py-3 flex items-center gap-3">
            <span className="text-2xl">🎉</span>
            <span className="font-semibold text-emerald-700 text-sm">All {upDays.length} rota days in the next 3 months have a Rota Lead</span>
          </div>''',
 '''          tbc.length > 0 ? (
          <button onClick={()=>setTab("Rota Calendar")} className="w-full text-left bg-amber-50 border border-amber-200 rounded-2xl px-4 py-3 flex items-center gap-3 hover:bg-amber-100">
            <span className="text-2xl">⏳</span>
            <span className="flex-1 min-w-0 text-sm">
              <span className="block font-semibold text-amber-800">All {upDays.length} rota days have a Rota Lead</span>
              <span className="block text-amber-700">{tbc.length} of them {tbc.length === 1 ? "is" : "are"} not confirmed yet — Rota Lead or Secondary to agree, or no Secondary</span>
            </span>
            <span className="text-amber-400 text-lg flex-shrink-0">›</span>
          </button>
          ) : (
          <div className="bg-emerald-50 border border-emerald-200 rounded-2xl px-4 py-3 flex items-center gap-3">
            <span className="text-2xl">🎉</span>
            <span className="font-semibold text-emerald-700 text-sm">All {upDays.length} rota days in the next 3 months have a Rota Lead and are confirmed</span>
          </div>
          )'''),
]
for f, strict in [(p, True), (os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), False)]:
    t = open(f, encoding="utf-8").read()
    for a, b in R:
        assert t.count(a) == 1 or not strict, (f, a[:60])
        t = t.replace(a, b)
    open(f, "w", encoding="utf-8").write(t)
print("patched", p)
