# Dashboard counts rota DAYS, one per date: a special that falls on a Sunday is
# one day with the Sunday, covered if either has a Rota Lead or Committee.
# Temple-closed days are left out. "Needs attention" shows the rota days in the
# next 3 months still to be confirmed (no Rota Lead, or Lead/Secondary not
# confirmed yet), matching the TBC marks on the Rota Schedule.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"

R = [
('''  const covered  = r => !!(r && (r.lead || r.committee));
  const unfilled = upcoming.filter(s => !covered(rotas[s.key]));
  const tbc      = upcoming.filter(s => { const r = rotas[s.key] || {}; return (r.lead && r.leadConfirmed === false) || ((r.secondary||[]).length && r.secondaryConfirmed === false); });

  // ── Rota year coverage ──
  const yearSlots   = allSlots.filter(s => new Date(s.date).getFullYear() === config.year);
  const yearCovered = yearSlots.filter(s => covered(rotas[s.key])).length;''',
'''  const covered  = r => !!(r && (r.lead || r.committee));
  // A slot is confirmed when Committee-led, or Lead and Secondary are both set and confirmed
  const confirmed = r => !!(r && (r.committee || (r.lead && r.leadConfirmed !== false
                       && (r.secondary||[]).length && r.secondaryConfirmed !== false)));
  // One entry per date: a special on a Sunday is the same day as the Sunday
  const byDay = slots => Object.values(slots.reduce((m, s) => { const d = ymdOf(s.date);
    (m[d] = m[d] || { day:d, date:s.date, slots:[] }).slots.push(s); return m; }, {}))
    .sort((a, b) => a.day < b.day ? -1 : 1);
  const dayCovered   = g => g.slots.some(s => covered(rotas[s.key]));
  const dayConfirmed = g => g.slots.some(s => confirmed(rotas[s.key]));
  const upDays   = byDay(upcoming);
  const unfilled = upDays.filter(g => !dayCovered(g));
  const tbc      = upDays.filter(g => dayCovered(g) && !dayConfirmed(g));   // has a lead, not confirmed yet
  const toConfirm = unfilled.length + tbc.length;

  // ── Rota year coverage (days, closed days left out) ──
  const yearDays    = byDay(allSlots.filter(s => new Date(s.date).getFullYear() === config.year && !isClosed(s)));
  const yearSlots   = yearDays;
  const yearCovered = yearDays.filter(dayCovered).length;
  const yearMissing = yearDays.filter(g => !dayCovered(g));
  const yearMissingAhead = yearMissing.filter(g => g.day >= todayStr).length;'''),
('''  const upcomingDays = [...new Set(upcoming.map(s => ymdOf(s.date)))];''',
 '''  const upcomingDays = upDays.map(g => g.day);'''),
('''    { n:tbc.length,      icon:"⏳", one:"week still TBC in the next 3 months", many:"weeks still TBC in the next 3 months", go:()=>setTab("Rota Calendar") },''',
 '''    { n:toConfirm,       icon:"⏳", one:"week still to be confirmed on the rota in the next 3 months", many:"weeks still to be confirmed on the rota in the next 3 months", go:()=>setTab("Rota Calendar") },'''),
('''          <Kpi label="Weeks covered" value={yearCovered + " / " + yearSlots.length} tone={yearCovered === yearSlots.length ? "green" : "indigo"}
            bar={yearSlots.length ? yearCovered / yearSlots.length : 0} onClick={()=>setTab("Rota Calendar")}
            sub={yearSlots.length - yearCovered + " without a Rota Lead"}/>
          <Kpi label="Confirmed (next 3 months)" value={(upcoming.length - unfilled.length - tbc.length) + " / " + upcoming.length}
            tone={tbc.length ? "amber" : "green"} bar={upcoming.length ? (upcoming.length - unfilled.length - tbc.length) / upcoming.length : 0}
            onClick={()=>setTab("Rota Calendar")} sub={tbc.length + " TBC · " + unfilled.length + " unfilled"}/>''',
 '''          <Kpi label={"Rota days covered · " + config.year} value={yearCovered + " / " + yearSlots.length} tone={yearCovered === yearSlots.length ? "green" : "indigo"}
            bar={yearSlots.length ? yearCovered / yearSlots.length : 0} onClick={()=>setTab("Rota Calendar")}
            sub={yearMissing.length ? yearMissing.length + " without a Rota Lead · " + yearMissingAhead + " still to come" : "Every day has a Rota Lead"}/>
          <Kpi label="Confirmed (next 3 months)" value={(upDays.length - toConfirm) + " / " + upDays.length}
            tone={toConfirm ? "amber" : "green"} bar={upDays.length ? (upDays.length - toConfirm) / upDays.length : 0}
            onClick={()=>setTab("Rota Calendar")} sub={tbc.length + " awaiting confirmation · " + unfilled.length + " unfilled"}/>'''),
('''                <div className="font-semibold text-red-700">{unfilled.length} slot{unfilled.length>1?"s":""} unfilled</div>
                <div className="text-red-500 text-sm">{upcoming.length - unfilled.length} of {upcoming.length} have a Rota Lead</div>''',
 '''                <div className="font-semibold text-red-700">{unfilled.length} rota day{unfilled.length>1?"s":""} without a Rota Lead</div>
                <div className="text-red-500 text-sm">{upDays.length - unfilled.length} of {upDays.length} have a Rota Lead</div>'''),
('''              {unfilled.map(s => (
                <span key={s.key} className="text-xs bg-white border border-red-200 text-red-700 rounded-lg px-2 py-1 font-medium">
                  {new Date(s.date).toLocaleDateString("en-GB",{day:"numeric",month:"short"})}{s.isSpecial ? " ⭐ " + s.label : ""}
                </span>
              ))}''',
 '''              {unfilled.map(g => (
                <span key={g.day} className="text-xs bg-white border border-red-200 text-red-700 rounded-lg px-2 py-1 font-medium">
                  {new Date(g.date).toLocaleDateString("en-GB",{day:"numeric",month:"short"})}{g.slots.filter(s => s.isSpecial).map(s => " ⭐ " + s.label).join("")}
                </span>
              ))}'''),
('''<span className="font-semibold text-emerald-700 text-sm">All {upcoming.length} rota days in the next 3 months have a Rota Lead</span>''',
 '''<span className="font-semibold text-emerald-700 text-sm">All {upDays.length} rota days in the next 3 months have a Rota Lead</span>'''),
]

def apply(path, strict=True):
    t = open(path, encoding="utf-8").read()
    for a, b in R:
        if t.count(a) != 1:
            assert not strict, "not found once in %s: %s" % (path, a[:90]); continue
        t = t.replace(a, b)
    open(path, "w", encoding="utf-8").write(t)
apply(p)
apply(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), strict=False)
print("patched", p)
