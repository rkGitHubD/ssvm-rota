# Sponsorship form: once an item is chosen, show its budget for the year — the budget line whose name has
# the item's name in it (e.g. Milk → "Pooja items — Full fat milk — 4 pints"): budgeted, achieved so far
# (that item's sponsorships in the year), % achieved and the shortfall, and with this sponsorship included.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''  const already = curArea ? (curArea.donations || []).filter(d => d.id !== f.id) : [];''',
'''  const already = curArea ? (curArea.donations || []).filter(d => d.id !== f.id) : [];
  // the item's budget line for the year of this sponsorship
  const bYear = dates.length ? parseInt(dates[0].slice(0, 4)) : new Date().getFullYear();
  const iWords = curArea ? curArea.name.toLowerCase().split(/[^a-z]+/).filter(w => w.length >= 3) : [];
  const bLine = iWords.length ? budgets.filter(b => b.year === bYear).flatMap(b => (b.lines || []).map(l => ({ b, l })))
    .find(({ l }) => iWords.every(w => ((l.label || "") + " " + l.cat).toLowerCase().includes(w))) : null;
  const firstOf = d => ((d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).slice().sort())[0] || d.startDate || "";
  const got = already.filter(d => String(firstOf(d)).slice(0, 4) === String(bYear)).reduce((t, d) => t + (parseFloat(d.amount) || 0), 0);
  const plusThis = got + (parseFloat(f.amount) || 0);''')
sub('''      {already.length > 0 && <div className="sm:col-span-2 text-xs text-slate-600 bg-white border border-indigo-100 rounded-lg px-2 py-1.5">Already sponsoring''',
'''      {curArea && (bLine ? (() => { const cost = lineCost(bLine.l), pct = cost ? Math.round(got * 100 / cost) : 0, pct2 = cost ? Math.round(plusThis * 100 / cost) : 0;
          return (
          <div className="sm:col-span-2 bg-white border border-indigo-100 rounded-lg p-2.5 space-y-1.5">
            <div className="text-xs font-bold text-slate-700">📒 {curArea.name} budget {bYear} <span className="font-normal text-slate-400">· {budgetLabel(bLine.b)} → {lineName(bLine.l)}</span></div>
            <div className="grid grid-cols-3 gap-2 text-center">
              <div><div className="text-[10px] text-slate-500">Budgeted</div><div className="text-sm font-black text-slate-800">{gbp0(cost)}</div></div>
              <div><div className="text-[10px] text-slate-500">Achieved</div><div className="text-sm font-black text-emerald-700">{gbp0(got)} <span className="text-[11px] font-bold">({pct}%)</span></div></div>
              <div><div className="text-[10px] text-slate-500">{got >= cost ? "Over" : "Shortfall"}</div><div className={"text-sm font-black " + (got >= cost ? "text-emerald-700" : "text-red-600")}>{gbp0(Math.abs(cost - got))} <span className="text-[11px] font-bold">({Math.abs(100 - pct)}%)</span></div></div>
            </div>
            <div className="h-2 bg-slate-100 rounded-full overflow-hidden flex"><div className="bg-emerald-500" style={{ width: Math.min(100, pct) + "%" }}/>
              {parseFloat(f.amount) > 0 && <div className="bg-emerald-300" style={{ width: Math.max(0, Math.min(100, pct2) - Math.min(100, pct)) + "%" }}/>}</div>
            {parseFloat(f.amount) > 0 && <div className="text-[11px] text-slate-500">With this sponsorship: {gbp0(plusThis)} ({pct2}%){plusThis < cost ? " · " + gbp0(cost - plusThis) + " still short" : plusThis > cost ? " · " + gbp0(plusThis - cost) + " over" : " · fully covered"}</div>}
          </div>); })()
        : <div className="sm:col-span-2 text-[11px] text-slate-400">No {bYear} budget line for {curArea.name} — add one in Finance → Budgets with “{curArea.name}” in its name to see budgeted and achieved here.</div>)}
      {already.length > 0 && <div className="sm:col-span-2 text-xs text-slate-600 bg-white border border-indigo-100 rounded-lg px-2 py-1.5">Already sponsoring''')
open(p, "w").write(s)
print("ok")
