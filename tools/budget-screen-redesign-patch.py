# Budget screen redesign: choose the budget at the top (defaults to the first from this year on); tiles for
# total, received and difference (£ and %); a Yearly/Half-yearly/Quarterly/Monthly/Weekly filter; a table of
# items (budget, met, left, %); + Add item from the sponsorable items (how many × per period × cost), tap a row
# to change or remove it; Save budget. Older sponsorships with no budget link count against their item's line.
import sys, os
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
new = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "budget-screen.jsx")).read()
a = s.index("function BudgetsPanel(")
b = s.index("// ── MD: Finance ──", a)
s = s[:a] + new + s[b:]
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''amount:parseFloat(d.amount) || 0, source:"Sponsorship", budgetLinks:d.budgetLinks || [] }); }));''',
    '''amount:parseFloat(d.amount) || 0, source:"Sponsorship", budgetLinks:d.budgetLinks || [], areaId:ar.id }); }));''')
sub('''    const cat = r.kind === "service" ? serviceBudgetCat(sevas.find(x => x.id === r.serviceId)) : streamCat(config, r.stream);
    place(row, cat, r.specialKey);''', '''    // a sponsorship with no budget link: its item's line in that year's budgets
    if (r.kind === "sponsor" && r.areaId) { const y = parseInt(String(r.date).slice(0, 4));
      const hit = budgets.filter(x => x.year === y).sort((a, b) => (a.kind === "yearly" ? 0 : 1) - (b.kind === "yearly" ? 0 : 1))
        .map(x => ({ x, l: (x.lines || []).find(l => l.itemId === r.areaId) })).find(z => z.l);
      if (hit) return put(hit.x.id, hit.l.id, row); }
    const cat = r.kind === "service" ? serviceBudgetCat(sevas.find(x => x.id === r.serviceId)) : streamCat(config, r.stream);
    place(row, cat, r.specialKey);''')
open(p, "w").write(s)
print("ok")
