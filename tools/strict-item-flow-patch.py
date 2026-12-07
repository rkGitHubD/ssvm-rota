# Strict flow: items list → budget → sponsorships.
#  - Sponsoring dropdown lists only the items in that year's budgets (this/next year before dates are chosen).
#  - Budget screen: lines that aren't tied to a sponsorable item get one tap to become items (matched items are
#    tied and take the line's name; the rest are created).
import sys, os
def patch(p, budget_only=False):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    def cut(a_txt, b_txt, new, inclusive_b=True):
        nonlocal s
        a = s.index(a_txt); b = s.index(b_txt, a) + (len(b_txt) if inclusive_b else 0); s = s[:a] + new + s[b:]
    # ── budget screen ──
    cut('''  // items whose budget line here has a fuller name: offer to rename the item to it''',
        '''showToast(renames.length + " item" + (renames.length === 1 ? "" : "s") + " renamed"); };
''', '''  // lines not tied to a sponsorable item yet: one tap makes each an item (an item of the same name is tied, else created)
  const untied = draft ? [] : lines.filter(l => !l.itemId && (l.label || "").trim());
  const [tieOpen, setTieOpen] = useState(false);
  const tieAll = () => { let sp = sponsorships.slice(); const tie = {};
    untied.forEach(l => { const nm = l.label.trim(), it = lineItemOf(sp, l), same = sp.find(x => !x.serviceId && x.name.trim().toLowerCase() === nm.toLowerCase());
      if (same) tie[l.id] = same.id;
      else if (it && !Object.values(tie).includes(it.id)) { sp = sp.map(x => x.id === it.id ? { ...x, name: nm } : x); tie[l.id] = it.id; }
      else { const id = uid(); sp.push({ id, name: nm, cat: l.cat && l.cat !== "Other" ? l.cat : "Pooja items", notes: "", donations: [] }); tie[l.id] = id; } });
    let bg = budgets.map(x => x.id === b.id ? { ...x, lines: (x.lines || []).map(l => tie[l.id] ? { ...l, itemId: tie[l.id], label: l.label.trim() } : l) } : x);
    // a renamed item's lines in other budgets follow
    Object.values(tie).forEach(id => { const it = sp.find(x => x.id === id); bg = renameItemAll(sp, bg, id, it.name).bg; });
    upSponsorships(sp); upBudgets(bg); setTieOpen(false); showToast(untied.length + " line" + (untied.length === 1 ? " is" : "s are") + " now sponsorable item" + (untied.length === 1 ? "" : "s")); };
''')
    cut('''        {renames.length > 0 && <div className="bg-amber-50 border border-amber-200 rounded-xl p-2.5 text-xs space-y-1.5">''',
        '''<button onClick={doRenames} className="w-full bg-amber-600 hover:bg-amber-700 text-white rounded-lg py-2 font-bold">Use the budget's names for these items</button></>}
        </div>}
''', '''        {untied.length > 0 && <div className="bg-amber-50 border border-amber-200 rounded-xl p-2.5 text-xs space-y-1.5">
          <div className="flex items-center gap-2"><span className="flex-1 text-amber-900"><b>{untied.length}</b> line{untied.length === 1 ? " isn't a sponsorable item" : "s aren't sponsorable items"} yet, so {untied.length === 1 ? "it" : "they"} can't be chosen in Sponsorships.</span>
            <button onClick={()=>setTieOpen(!tieOpen)} className="text-amber-800 font-bold">{tieOpen ? "Hide" : "See"}</button></div>
          {tieOpen && <><div className="space-y-0.5">{untied.map(l => { const it = lineItemOf(items, l); return <div key={l.id} className="text-slate-700"><b>{l.label}</b> <span className="text-slate-400">{it ? "— ties to " + it.name + (it.name !== l.label.trim() ? " (renamed to this)" : "") : "— new item"}</span></div>; })}</div>
            <button onClick={tieAll} className="w-full bg-amber-600 hover:bg-amber-700 text-white rounded-lg py-2 font-bold">Make {untied.length === 1 ? "it a sponsorable item" : "them sponsorable items"}</button></>}
        </div>}
''')
    if budget_only: open(p, "w").write(s); return
    # ── sponsorship form: only budget items ──
    sub('''  const choices = items.filter(a => !a.serviceId || (initial.itemKey === "a:" + a.id)).sort(byName);''', '')
    sub('''  const bLine = curArea ? (dates.length ? [bYear] : [nowY, nowY + 1]).map(y => {''',
        '''  // only the items in the budgets of the sponsorship's year (this and next year before dates are chosen)
  const bYears = dates.length ? [bYear] : [nowY, nowY + 1];
  const inBudgets = budgets.filter(b => bYears.includes(b.year)).flatMap(b => (b.lines || []).map(l => lineItemOf(items, l))).filter(Boolean);
  const choices = items.filter(a => !a.serviceId && inBudgets.some(x => x.id === a.id) || initial.itemKey === "a:" + a.id).sort(byName);
  const bLine = curArea ? (dates.length ? [bYear] : [nowY, nowY + 1]).map(y => {''')
    sub('''      return c.find(({ l }) => l.itemId === curArea.id) || (iWords.length ? c.find(({ l }) => !l.itemId && iWords.every(w => ((l.label || "") + " " + l.cat).toLowerCase().includes(w))) : null);''',
        '''      return c.find(({ l }) => { const it = lineItemOf(items, l); return it && it.id === curArea.id; }) || null;''')
    sub('''        {choices.length === 0 && <span className="text-[11px] font-normal text-amber-700">Add items first under “Items that can be sponsored” below</span>}</label>''',
        '''        {choices.length === 0 && <span className="text-[11px] font-normal text-amber-700">No items in the {bYears.join(" or ")} budget yet — add them in Finance → Budgets</span>}</label>''')
    sub('''      {curArea && !selB && <div className="sm:col-span-2 text-[11px] text-slate-500">{curArea.name} isn't in the {dates.length ? bYear : nowY + " or " + (nowY + 1)} budget — tie a budget line to it in Finance → Budgets to see budgeted and achieved.</div>}''',
        '''      {curArea && !selB && <div className="sm:col-span-2 text-[11px] text-amber-700">{curArea.name} isn't in the {bYears.join(" or ")} budget — add it in Finance → Budgets.</div>}''')
    open(p, "w").write(s)
here = os.path.dirname(os.path.abspath(__file__))
patch(sys.argv[1] if len(sys.argv) > 1 else "Index.html")
if len(sys.argv) < 2: patch(os.path.join(here, "budget-screen.jsx"), True)
print("ok")
