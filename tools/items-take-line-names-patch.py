# Budget screen: "Use the budget's names for the items" — items matched to a line with a fuller name
# (e.g. Honey → "Honey — 1 bottle each week") are renamed to it, and the lines tied to them.
import sys, os
def patch(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  const saveLines = () =>''', '''  // items whose budget line here has a fuller name: offer to rename the item to it
  const renames = draft ? [] : lines.map(l => ({ l, it: lineItemOf(items, l) }))
    .filter(({ l, it }) => it && (l.label || "").trim() && it.name.trim().toLowerCase() !== l.label.trim().toLowerCase()
      && !items.some(x => x.id !== it.id && x.name.trim().toLowerCase() === l.label.trim().toLowerCase()))
    .filter((r, i, a) => a.findIndex(z => z.it.id === r.it.id) === i);
  const [renOpen, setRenOpen] = useState(false);
  const doRenames = () => { const to = {}; renames.forEach(({ l, it }) => { to[it.id] = l.label.trim(); });
    upSponsorships(sponsorships.map(a => to[a.id] ? { ...a, name: to[a.id] } : a));
    upBudgets(budgets.map(x => x.id === b.id ? { ...x, lines: (x.lines || []).map(l => { const r = renames.find(z => z.l.id === l.id); return r ? { ...l, itemId: r.it.id } : l; }) } : x));
    setRenOpen(false); showToast(renames.length + " item" + (renames.length === 1 ? "" : "s") + " renamed"); };
  const saveLines = () =>''')
    sub('''        {b.kind === "yearly" && <div className="flex bg-slate-100 rounded-lg p-0.5 gap-0.5">''',
    '''        {renames.length > 0 && <div className="bg-amber-50 border border-amber-200 rounded-xl p-2.5 text-xs space-y-1.5">
          <div className="flex items-center gap-2"><span className="flex-1 text-amber-900"><b>{renames.length}</b> sponsorable item{renames.length === 1 ? " has" : "s have"} a shorter name than in this budget.</span>
            <button onClick={()=>setRenOpen(!renOpen)} className="text-amber-800 font-bold">{renOpen ? "Hide" : "See"}</button></div>
          {renOpen && <><div className="space-y-0.5">{renames.map(({ l, it }) => <div key={l.id} className="text-slate-700">{it.name} <span className="text-slate-400">→</span> <b>{l.label}</b></div>)}</div>
            <button onClick={doRenames} className="w-full bg-amber-600 hover:bg-amber-700 text-white rounded-lg py-2 font-bold">Use the budget's names for these items</button></>}
        </div>}
        {b.kind === "yearly" && <div className="flex bg-slate-100 rounded-lg p-0.5 gap-0.5">''')
    open(p, "w").write(s)
here = os.path.dirname(os.path.abspath(__file__))
patch(sys.argv[1] if len(sys.argv) > 1 else "Index.html")
if len(sys.argv) < 2: patch(os.path.join(here, "budget-screen.jsx"))
print("ok")
