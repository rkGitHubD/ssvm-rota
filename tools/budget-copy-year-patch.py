# Budgets: "Copy 2026 → 2027" with a % increase on rates (quantities unchanged).
# Copies every budget of the year shown that the next year doesn't have yet (same
# kind and name); festival budgets move to the same date a year later and lose
# their link to this year's special occasion. Also: PDF wording "Received".
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)

sub('''  const bar = (c, g) => <div className="h-2 bg-slate-100 rounded-full overflow-hidden">''',
'''  // Copy this year's budgets to the next year, rates up by `pct` %
  const [copyOpen, setCopyOpen] = useState(false);
  const [pct, setPct] = useState("1");
  const sameName = (a, b) => a.replace(/\\b\\d{4}\\b/g, "").trim().toLowerCase() === b.replace(/\\b\\d{4}\\b/g, "").trim().toLowerCase();
  const toCopy = list.filter(b => !budgets.some(x => x.year === year + 1 && x.kind === b.kind && (b.kind === "yearly" || sameName(x.name, b.name))));
  const copyYear = () => {
    const k = 1 + (parseFloat(pct) || 0) / 100;
    if (!(k > 0)) return showToast("Enter a valid percentage", "error");
    const made = toCopy.map(b => ({ ...b, id: uid(), year: year + 1,
      name: b.name.replace(new RegExp("\\\\b" + year + "\\\\b", "g"), String(year + 1)),
      ...(b.date ? { date: (parseInt(b.date.slice(0, 4)) + 1) + b.date.slice(4) } : {}), specialKey: "",
      notes: ((b.notes ? b.notes + " · " : "") + "Copied from " + year + (parseFloat(pct) ? ", rates +" + pct + "%" : "")).trim(),
      lines: (b.lines || []).map(l => ({ ...l, id: uid(), rate: (Math.round((parseFloat(l.rate) || 0) * k * 100) / 100).toFixed(2) })) }));
    upBudgets([...budgets, ...made]);
    setCopyOpen(false); setYear(year + 1); setOpen(null);
    showToast(made.length + " budget" + (made.length === 1 ? "" : "s") + " copied to " + (year + 1) + (parseFloat(pct) ? " with rates +" + pct + "%" : ""));
  };
  const bar = (c, g) => <div className="h-2 bg-slate-100 rounded-full overflow-hidden">''')
sub('''        {list.length > 0 && <button onClick={pdf} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-2 rounded-xl font-bold">🖨 PDF</button>}''',
'''        {list.length > 0 && <button onClick={pdf} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-2 rounded-xl font-bold">🖨 PDF</button>}
        {toCopy.length > 0 && !form && <button onClick={()=>setCopyOpen(!copyOpen)} className="text-xs bg-white border border-indigo-200 hover:bg-indigo-50 text-indigo-700 px-3 py-2 rounded-xl font-bold">⧉ Copy to {year + 1}</button>}''')
sub('''      {form && <BudgetForm key={form.id || "new"} initial={form}''', '''      {copyOpen && toCopy.length > 0 && (
        <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 space-y-2 text-sm">
          <div className="font-semibold text-indigo-800">Copy {year} budgets to {year + 1}</div>
          <div className="text-xs text-slate-600">{toCopy.map(b => budgetLabel(b)).join(" · ")}</div>
          <div className="flex items-center gap-2 flex-wrap">
            <label className="text-xs font-semibold text-slate-600 flex items-center gap-1.5">Increase rates by
              <input type="number" step="0.1" value={pct} onChange={e=>setPct(e.target.value)} className="w-20 border border-slate-200 rounded-lg px-2 py-1 text-sm bg-white"/> %</label>
            <span className="text-xs text-slate-500">{year} {gbp2(toCopy.reduce((t, b) => t + budgetCost(b), 0))} → {year + 1} {gbp2(toCopy.reduce((t, b) => t + (b.lines || []).reduce((x, l) => x + (parseFloat(l.qty) || 0) * Math.round((parseFloat(l.rate) || 0) * (1 + (parseFloat(pct) || 0) / 100) * 100) / 100, 0), 0))}</span>
          </div>
          <p className="text-[11px] text-slate-500">Quantities stay the same; each rate goes up and is rounded to the penny. Festival budgets move to the same date in {year + 1} — check the dates, as festivals move. Budgets {year + 1} already has aren't copied again.</p>
          <div className="flex gap-2">
            <button onClick={copyYear} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-xs font-bold">Copy {toCopy.length} budget{toCopy.length === 1 ? "" : "s"}</button>
            <button onClick={()=>setCopyOpen(false)} className="text-xs text-slate-500 px-2">Cancel</button>
          </div>
        </div>)}
      {form && <BudgetForm key={form.id || "new"} initial={form}''')
sub('''stats:[["Budgeted", gbp2(cost)], ["Sponsored", gbp2(got)],''', '''stats:[["Budgeted", gbp2(cost)], ["Received", gbp2(got)],''')
sub('''note:"Sponsored = sponsorship money linked to each budget. Other income (Rota Sheets and hundi) is shown for reference and is not counted against the budgets." }''',
    '''note:"Received = sponsorship money linked to each budget, plus service donations on closed Rota Sheets (yearly budget). Other income (the rest of the Rota Sheets and hundi) is shown for reference and is not counted against the budgets." }''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
