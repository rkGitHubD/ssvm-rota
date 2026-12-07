# One name per item: renaming an item (Sponsorships list or a budget row) renames the budget lines tied to it,
# and the other way round. Items list gets "Merge into…" for duplicates: sponsorships and budget lines move to
# the kept item, the duplicate goes.
import sys, os
def patch(p, budget_only=False):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    if not budget_only:
        sub('''const nameWords = n =>''', '''// Rename item `id` to `name` and every budget line tied to (or named after) it
function renameItemAll(sponsorships, budgets, id, name) {
  const sp = sponsorships.map(a => a.id === id ? { ...a, name } : a);
  const bg = budgets.map(b => ({ ...b, lines: (b.lines || []).map(l => { const it = lineItemOf(sponsorships, l); return it && it.id === id ? { ...l, itemId: id, label: name } : l; }) }));
  return { sp, bg };
}
// Merge item `fromId` into `toId`: its sponsorships and budget lines move across, it goes
function mergeItemAll(sponsorships, budgets, fromId, toId) {
  const from = sponsorships.find(a => a.id === fromId), to = sponsorships.find(a => a.id === toId);
  const sp = sponsorships.filter(a => a.id !== fromId).map(a => a.id === toId ? { ...a, donations: [...(a.donations || []), ...(from.donations || [])] } : a);
  let twice = [];
  const bg = budgets.map(b => { let has = (b.lines || []).some(l => { const it = lineItemOf(sponsorships, l); return it && it.id === toId; });
    const lines = (b.lines || []).map(l => { const it = lineItemOf(sponsorships, l); if (!it || it.id !== fromId) return l;
      if (has) twice.push(budgetLabel(b)); has = true; return { ...l, itemId: toId, label: to.name }; });
    return { ...b, lines }; });
  return { sp, bg, twice };
}
const nameWords = n =>''')
        sub('''function MDSponsorships({ sponsorships=[], upSponsorships, showToast, sevas=[], budgets=[], config={}, donors=[], upDonors=()=>{} }) {''',
            '''function MDSponsorships({ sponsorships=[], upSponsorships, showToast, sevas=[], budgets=[], upBudgets=null, config={}, donors=[], upDonors=()=>{} }) {''')
        sub('''<MDSponsorships sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast} sevas={sevas} budgets={budgets}''',
            '''<MDSponsorships sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast} sevas={sevas} budgets={budgets} upBudgets={upBudgets}''')
        sub('''    upSponsorships(items.map(x => x.id === a.id ? { ...x, name: n } : x)); setRenId(null); showToast("Renamed to " + n); };''',
            '''    const r = renameItemAll(items, budgets, a.id, n); upSponsorships(r.sp); if (upBudgets) upBudgets(r.bg); setRenId(null); showToast("Renamed to " + n + (upBudgets ? " — and in the budgets" : "")); };
  const [mergeId, setMergeId] = useState(null), [mergeTo, setMergeTo] = useState("");
  const mergeItem = a => { const to = items.find(x => x.id === mergeTo); if (!to) return showToast("Choose the item to keep","error");
    const r = mergeItemAll(items, budgets, a.id, to.id); upSponsorships(r.sp); if (upBudgets) upBudgets(r.bg); setMergeId(null); setMergeTo("");
    showToast(a.name + " merged into " + to.name + (r.twice.length ? " — " + r.twice.join(", ") + " now has it twice: remove one line there" : ""), r.twice.length ? "error" : undefined); };''')
        sub('''              {renId === a.id
                ? <><input value={renTo}''', '''              {mergeId === a.id
                ? <><span className="text-xs text-slate-600 whitespace-nowrap">Merge <b>{a.name}</b> into</span>
                    <select value={mergeTo} onChange={e=>setMergeTo(e.target.value)} className={ic+" flex-1 min-w-0"}><option value="">Choose the item to keep…</option>
                      {items.filter(x => !x.serviceId && x.id !== a.id).sort(byName).map(x => <option key={x.id} value={x.id}>{x.name}</option>)}</select>
                    <button onClick={()=>mergeItem(a)} className="text-xs bg-amber-600 text-white px-2.5 py-1.5 rounded-lg font-bold">Merge</button>
                    <button onClick={()=>setMergeId(null)} className="text-xs text-slate-500">Cancel</button></>
              : renId === a.id
                ? <><input value={renTo}''')
        sub('''                    <button onClick={()=>{ setRenId(a.id); setRenTo(a.name); }} className="text-xs text-indigo-600">Rename</button>''',
            '''                    <button onClick={()=>{ setRenId(a.id); setRenTo(a.name); setMergeId(null); }} className="text-xs text-indigo-600">Rename</button>
                    <button onClick={()=>{ setMergeId(a.id); setMergeTo(""); setRenId(null); }} className="text-xs text-amber-700" title="This is a duplicate of another item">Merge</button>''')
    # budget screen: name field in the row; saving renames the item everywhere
    sub('''                  <div className="grid grid-cols-3 gap-2 items-end">
                    <label className={lbl}>How many<input type="number" min="0" value={l.qty} onChange={e=>setL(l.id, "qty", e.target.value)} className={ic}/></label>''',
        '''                  <label className={lbl + " mb-2"}>Name{lineItemOf(items, l) ? " (also renames the sponsorable item)" : ""}<input value={l.label || ""} onChange={e=>setL(l.id, "label", e.target.value)} className={ic}/></label>
                  <div className="grid grid-cols-3 gap-2 items-end">
                    <label className={lbl}>How many<input type="number" min="0" value={l.qty} onChange={e=>setL(l.id, "qty", e.target.value)} className={ic}/></label>''')
    sub('''  const saveLines = () => { upBudgets(budgets.map(x => x.id === b.id ? { ...x, lines: draft.map(l => { const it = lineItemOf(items, l); return it && !l.itemId ? { ...l, itemId: it.id } : l; }) } : x));''',
        '''  const saveLines = () => {
    // a renamed line renames its item (and that item's lines in other budgets)
    const old = b.lines || [], tied = draft.map(l => { const o = old.find(x => x.id === l.id), it = lineItemOf(items, o || l) || lineItemOf(items, l); return { l: it && !l.itemId ? { ...l, itemId: it.id } : l, it }; });
    for (const { l } of tied) if (!(l.label || "").trim()) return showToast("Every item needs a name", "error");
    const ren = tied.filter(({ l, it }) => it && l.label.trim() !== it.name);
    for (const { l, it } of ren) if (items.some(x => x.id !== it.id && x.name.trim().toLowerCase() === l.label.trim().toLowerCase())) return showToast("There's already an item called " + l.label.trim() + " — use Merge in Sponsorships → Items that can be sponsored", "error");
    let sp = sponsorships, bg = budgets.map(x => x.id === b.id ? { ...x, lines: tied.map(z => ({ ...z.l, label: z.l.label.trim() })) } : x);
    ren.forEach(({ l, it }) => { const r = renameItemAll(sp, bg, it.id, l.label.trim()); sp = r.sp; bg = r.bg; });
    if (ren.length) upSponsorships(sp);
    upBudgets(bg);''')
    sub('''setDraft(null); setOpenLine(null); showToast("Budget saved"); };''', '''setDraft(null); setOpenLine(null); showToast("Budget saved" + (ren.length ? " — " + ren.length + " item" + (ren.length === 1 ? "" : "s") + " renamed" : "")); };''')
    open(p, "w").write(s)
here = os.path.dirname(os.path.abspath(__file__))
patch(sys.argv[1] if len(sys.argv) > 1 else "Index.html")
if len(sys.argv) < 2: patch(os.path.join(here, "budget-screen.jsx"), True)
print("ok")
