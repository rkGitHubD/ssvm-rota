# Rota & people tiles: order Rota days covered, Rota Sheets closed, Rota
# confirmation, Members. The year tile shows how its total is made up
# ("52 Sundays + 6 other days − 1 closed") and lists the other days.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
R = [
('''  const doneDays = yearDays.filter(g => g.day < todayStr);''',
 '''  const doneDays = yearDays.filter(g => g.day < todayStr);
  // How the year's total is made up: Sundays + other (special) days − closed days
  const yearAll    = byDay(allSlots.filter(s => new Date(s.date).getFullYear() === config.year));
  const isSundayG  = g => new Date(g.day + "T12:00:00").getDay() === 0;
  const ySundays   = yearAll.filter(isSundayG).length;
  const yOther     = yearAll.filter(g => !isSundayG(g));
  const yClosed    = yearAll.filter(g => closedOn(itineraries, g.day)).length;
  const dayName    = g => new Date(g.day + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short" })
                        + " " + g.slots.map(s => s.label || s.tag || "Special").join(" & ");'''),
('''          <Kpi label={"Rota days covered · " + config.year} value={doneDays.length + " / " + yearDays.length} tone="indigo"
            bar={yearDays.length ? doneDays.length / yearDays.length : 0} onClick={()=>setTab("Rota Calendar")}
            sub={(yearDays.length - doneDays.length) + " still to come" + (yearMissingAhead ? " · " + yearMissingAhead + " without a Rota Lead" : "")}/>
          <Kpi label="Confirmed (next 3 months)" value={(upDays.length - toConfirm) + " / " + upDays.length}
            tone={toConfirm ? "amber" : "green"} bar={upDays.length ? (upDays.length - toConfirm) / upDays.length : 0}
            onClick={()=>setTab("Rota Calendar")} sub={tbc.length + " awaiting confirmation · " + unfilled.length + " unfilled"}/>
          <Kpi label="Members" value={active.length} onClick={()=>openMD("members")}
            sub={nOf(nLead,"lead","leads") + " · " + nSec + " secondary · " + nOf(nVol,"volunteer","volunteers")}/>
          <Kpi label={"Rota Sheets closed · " + config.year} value={sheetsDone + " / " + doneDays.length} onClick={()=>setTab("Rota Sheet")}
            tone={sheetsDone === doneDays.length ? "green" : "amber"} bar={doneDays.length ? sheetsDone / doneDays.length : 0}
            sub={sheetsDone + " out of " + doneDays.length + " finished rota days" + (openSheets ? " · " + openSheets + " still open" : "")}/>''',
 '''          <Kpi label={"Rota days covered · " + config.year} value={doneDays.length + " / " + yearDays.length} tone="indigo"
            bar={yearDays.length ? doneDays.length / yearDays.length : 0} onClick={()=>setTab("Rota Calendar")}
            sub={<>
              <span className="block">{ySundays} Sundays + {yOther.length} other day{yOther.length === 1 ? "" : "s"} − {yClosed} closed</span>
              <span className="block">{(yearDays.length - doneDays.length) + " still to come" + (yearMissingAhead ? " · " + yearMissingAhead + " without a Rota Lead" : "")}</span>
              {yOther.length > 0 && <span className="block mt-1 text-[10px] leading-snug text-slate-400">Other days: {yOther.map(dayName).join(" · ")}</span>}
            </>}/>
          <Kpi label={"Rota Sheets closed · " + config.year} value={sheetsDone + " / " + doneDays.length} onClick={()=>setTab("Rota Sheet")}
            tone={sheetsDone === doneDays.length ? "green" : "amber"} bar={doneDays.length ? sheetsDone / doneDays.length : 0}
            sub={sheetsDone + " out of " + doneDays.length + " finished rota days" + (openSheets ? " · " + openSheets + " still open" : "")}/>
          <Kpi label="Rota confirmation · next 3 months" value={(upDays.length - toConfirm) + " / " + upDays.length}
            tone={toConfirm ? "amber" : "green"} bar={upDays.length ? (upDays.length - toConfirm) / upDays.length : 0}
            onClick={()=>setTab("Rota Calendar")} sub={tbc.length + " awaiting confirmation · " + unfilled.length + " unfilled"}/>
          <Kpi label="Members" value={active.length} onClick={()=>openMD("members")}
            sub={nOf(nLead,"lead","leads") + " · " + nSec + " secondary · " + nOf(nVol,"volunteer","volunteers")}/>'''),
]
for f, strict in [(p, True), (os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), False)]:
    t = open(f, encoding="utf-8").read()
    for a, b in R:
        assert t.count(a) == 1 or not strict, (f, a[:60])
        t = t.replace(a, b)
    open(f, "w", encoding="utf-8").write(t)
print("patched", p)
