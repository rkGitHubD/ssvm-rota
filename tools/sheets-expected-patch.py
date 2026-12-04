# Rota Sheets tile: a closed sheet is expected for every finished rota day
# (one per date, closed-temple days left out) of the rota year:
# "1 / 51 — rota sheets closed for finished rota days".
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
R = [
('''  const sheetsYear = rotaSheets.filter(s => ymdOf(s.date).slice(0,4) === String(yr));''',
 '''  const sheetsYear = rotaSheets.filter(s => ymdOf(s.date).slice(0,4) === String(yr));
  // Every finished rota day of the rota year should have a closed Rota Sheet
  const doneDays = yearDays.filter(g => g.day < todayStr);
  const closedSheetDays = new Set(rotaSheets.filter(s => s.status === "closed").map(s => ymdOf(s.date)));
  const sheetsDone = doneDays.filter(g => closedSheetDays.has(g.day)).length;'''),
('''          <Kpi label="Rota Sheets" value={sheetsYear.filter(s=>s.status==="closed").length} onClick={()=>setTab("Rota Sheet")}
            sub={"closed in " + yr + (openSheets ? " · " + openSheets + " past one" + (openSheets===1?"":"s") + " still open" : "")}/>''',
 '''          <Kpi label={"Rota Sheets closed · " + config.year} value={sheetsDone + " / " + doneDays.length} onClick={()=>setTab("Rota Sheet")}
            tone={sheetsDone === doneDays.length ? "green" : "amber"} bar={doneDays.length ? sheetsDone / doneDays.length : 0}
            sub={sheetsDone + " out of " + doneDays.length + " finished rota days" + (openSheets ? " · " + openSheets + " still open" : "")}/>'''),
]
for f, strict in [(p, True), (os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), False)]:
    t = open(f, encoding="utf-8").read()
    for a, b in R:
        assert t.count(a) == 1 or not strict, (f, a[:60])
        t = t.replace(a, b)
    open(f, "w", encoding="utf-8").write(t)
print("patched", p)
