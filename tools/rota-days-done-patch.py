# Year tile: "Rota days · 2026 — 51 / 58": total = every Sunday + specials on
# other days − closed days; done = those up to the last one before today.
# The Rota Sheets tile uses the same done count (1 / 51).
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
R = [
('''          <Kpi label={"Rota days covered · " + config.year} value={yearCovered + " / " + yearSlots.length} tone={yearCovered === yearSlots.length ? "green" : "indigo"}
            bar={yearSlots.length ? yearCovered / yearSlots.length : 0} onClick={()=>setTab("Rota Calendar")}
            sub={yearMissing.length ? yearMissing.length + " without a Rota Lead · " + yearMissingAhead + " still to come" : "Every day has a Rota Lead"}/>''',
 '''          <Kpi label={"Rota days covered · " + config.year} value={doneDays.length + " / " + yearDays.length} tone="indigo"
            bar={yearDays.length ? doneDays.length / yearDays.length : 0} onClick={()=>setTab("Rota Calendar")}
            sub={(yearDays.length - doneDays.length) + " still to come" + (yearMissingAhead ? " · " + yearMissingAhead + " without a Rota Lead" : "")}/>'''),
]
for f, strict in [(p, True), (os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), False)]:
    t = open(f, encoding="utf-8").read()
    for a, b in R:
        assert t.count(a) == 1 or not strict, (f, a[:60])
        t = t.replace(a, b)
    open(f, "w", encoding="utf-8").write(t)
print("patched", p)
