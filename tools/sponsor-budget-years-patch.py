# Sponsoring (budget item) lists this year's and next year's budgets (and the dates' year), not only the dates' year.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
o = '  const bOptions = budgets.filter(b => b.year === bYear || links.some(l => l.budgetId === b.id))'
assert s.count(o) == 1; open(p, "w").write(s.replace(o, '  const nowY = new Date().getFullYear();\n  const bOptions = budgets.filter(b => b.year === bYear || b.year === nowY || b.year === nowY + 1 || links.some(l => l.budgetId === b.id))'))
