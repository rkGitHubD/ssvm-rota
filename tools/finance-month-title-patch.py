# Finance: give the month filter a heading so it's clear it filters the Rota Sheet
# income below it (not the budgets above).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
old = '''      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4">
        <div className="flex flex-wrap gap-2 items-center">
          <span className="text-xs font-semibold text-slate-500 mr-1">Filter:</span>'''
new = '''      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-2">
        <div>
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">💷 Rota Sheet income</h3>
          <p className="text-xs text-slate-400 mt-0.5">From closed Rota Sheets and hundi counts. Pick a month to see only that month in everything below.</p>
        </div>
        <div className="flex flex-wrap gap-2 items-center">
          <span className="text-xs font-semibold text-slate-500 mr-1">Show month:</span>'''
assert s.count(old) == 1
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
