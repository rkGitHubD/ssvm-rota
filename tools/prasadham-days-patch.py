# Prasadham counts use the next 8 rota DAYS (one per date, closed days left
# out): a special on a Sunday is one day, with prasadham if either slot has it.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
R = [
('''  const next8 = allSlots.filter(s => new Date(s.date) >= today && !isClosed(s)).slice(0, 8);
  const noPrasadham = prasadham.length ? next8.filter(s => !(rotas[s.key]||{}).prasadhamId).length : 0;''',
 '''  const next8 = byDay(allSlots.filter(s => new Date(s.date) >= today && !isClosed(s))).slice(0, 8);   // rota days
  const hasPrasadham = g => g.slots.some(s => (rotas[s.key]||{}).prasadhamId);
  const noPrasadham = prasadham.length ? next8.filter(g => !hasPrasadham(g)).length : 0;'''),
('''  const nextPrasadham = next8.length - (prasadham.length ? next8.filter(s => !(rotas[s.key]||{}).prasadhamId).length : next8.length);''',
 '''  const nextPrasadham = prasadham.length ? next8.filter(hasPrasadham).length : 0;'''),
]
for f, strict in [(p, True), (os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), False)]:
    t = open(f, encoding="utf-8").read()
    for a, b in R:
        assert t.count(a) == 1 or not strict, (f, a[:60])
        t = t.replace(a, b)
    open(f, "w", encoding="utf-8").write(t)
print("patched", p)
