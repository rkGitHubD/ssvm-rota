# Finance: "Rota Report income & expenses" box holds the month buttons AND the totals tiles; Hundi collections
# and Gift Aid move to the end as their own sections.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">💷 Rota Report income</h3>
          <p className="text-xs text-slate-400 mt-0.5">From closed Rota Reports and hundi counts. Pick a month to see only that month in everything below.</p>''',
    '''          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">💷 Rota Report income &amp; expenses</h3>
          <p className="text-xs text-slate-400 mt-0.5">From closed Rota Reports and hundi counts. Pick a month to see only that month here and in the tables below.</p>''')
a = s.index('''      {hundiPanel}
      <GiftAidPanel sheets={sorted}''')
b = s.index('''      {/* KPI summary */}''', a)
moved = s[a:b]
s = s[:a] + s[b:]
# close the filter box after the KPI grid instead of before it
sub('''          );})}
        </div>
      </div>

      {/* KPI summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">''', '''          );})}
        </div>

      {/* KPI summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 pt-2">''')
sub('''          <div className="flex justify-between text-xs"><span className="text-slate-500">🪣 Hundi</span><span className="font-bold">{fmt(totalHundi)}</span></div>
        </div>
      </div>
''', '''          <div className="flex justify-between text-xs"><span className="text-slate-500">🪣 Hundi</span><span className="font-bold">{fmt(totalHundi)}</span></div>
        </div>
      </div>
      </div>
''')
# hundi + gift aid at the end of the Finance page
n = s.index("📒 Balance Sheet — Session by Session")
e = s.index('''    </div>
  );
}''', n)
s = s[:e] + moved + s[e:]
open(p, "w").write(s)
print("ok")
