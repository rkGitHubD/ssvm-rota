# 1) Dashboard "Needs attention": a first line counting down to the next special
#    occasion / dated pooja ("Diwali — Sun 13 Dec · in 9 days").
# 2) Wording: "9 weeks in the next 3 months aren't confirmed yet".
# 3) Temple-closed days never ask for a Rota Lead: Rota Calendar (cells, phone
#    dots, side panel, upcoming list, list view), Rota detail, dashboard Next
#    Rota and the printed Rota Schedule show "Temple closed" instead.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)

DASH = [
# countdown data
('''  const attention = [''', '''  // Next special occasion or dated pooja/event (not a closure), from today
  const nextOccasion = (() => {
    const c = [];
    allSlots.forEach(s => { if (s.isSpecial && ymdOf(s.date) >= todayStr && !isClosed(s)) c.push({ day: ymdOf(s.date), name: s.label || s.tag || "Special occasion" }); });
    itineraries.forEach(it => { if (it.published && it.date && !isClosure(it) && it.date >= todayStr) c.push({ day: it.date, name: it.title || "Pooja", time: it.time }); });
    c.sort((a, b) => a.day < b.day ? -1 : 1);
    if (!c.length) return null;
    const names = [...new Set(c.filter(x => x.day === c[0].day).map(x => x.name))];
    const days = Math.round((new Date(c[0].day + "T12:00:00") - new Date(todayStr + "T12:00:00")) / 86400000);
    return { day: c[0].day, names, days, time: c[0].time };
  })();
  const attention = ['''),
('''    { n:toConfirm,       icon:"⏳", one:"week still to be confirmed on the rota in the next 3 months", many:"weeks still to be confirmed on the rota in the next 3 months", go:()=>setTab("Rota Calendar") },''',
 '''    { n:toConfirm,       icon:"⏳", one:"week in the next 3 months isn't confirmed yet", many:"weeks in the next 3 months aren't confirmed yet", go:()=>setTab("Rota Calendar") },'''),
('''          {attention.length === 0 && (''', '''          {nextOccasion && (
            <button onClick={()=>setTab("Rota Calendar")} className="w-full px-4 py-3 flex items-center gap-3 text-left bg-violet-50 hover:bg-violet-100">
              <span className="text-lg w-6 text-center flex-shrink-0">🪔</span>
              <span className="flex-1 min-w-0 text-sm text-slate-700">
                <b className="text-violet-800">{nextOccasion.days === 0 ? "Today" : nextOccasion.days === 1 ? "Tomorrow" : nextOccasion.days + " days"}</b>
                {nextOccasion.days > 1 ? " to " : ": "}<b className="text-slate-900">{nextOccasion.names.join(" & ")}</b>
                <span className="text-slate-500"> · {new Date(nextOccasion.day + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short" })}{nextOccasion.time ? " " + nextOccasion.time : ""}</span>
              </span>
              <span className="text-slate-300 text-lg flex-shrink-0">›</span>
            </button>
          )}
          {attention.length === 0 && ('''),
# Next Rota: lead line on a closed day
('''                    {lead ? <span className="font-semibold text-emerald-700 text-sm">{lead}</span>
                          : <span className="font-semibold text-red-400 text-sm">Not assigned</span>}''',
 '''                    {lead ? <span className="font-semibold text-emerald-700 text-sm">{lead}</span>
                          : closedOn(itineraries, nextDateStr) ? <span className="text-slate-400 text-xs">Not needed — temple closed</span>
                          : <span className="font-semibold text-red-400 text-sm">Not assigned</span>}'''),
]
for a, b in DASH: sub(a, b)

# ── Rota Calendar: month cells ──
sub('''                const filled   = r?.lead;
                const tbc      = filled && r.leadConfirmed === false;   // assigned, not yet agreed''',
'''                const closed   = !!(s && closedOn(itineraries, localDay(cellDate)));   // temple closed: no lead needed
                const filled   = r?.lead;
                const tbc      = filled && r.leadConfirmed === false;   // assigned, not yet agreed''')
sub('''                else if (special)          bg = "bg-violet-100";''', '''                else if (closed)           bg = "bg-slate-100";
                else if (special)          bg = "bg-violet-100";''')
sub('''                             : special ? "bg-violet-600"''', '''                             : closed ? "bg-slate-400"
                             : special ? "bg-violet-600"''')
sub('''                        {(!personFilter || !personInSlot) && (leadName
                          ? <div''', '''                        {(!personFilter || !personInSlot) && (closed && !leadName
                          ? <div className="font-semibold text-slate-500 truncate">🚫 Closed</div>
                          : leadName
                          ? <div''')
sub('''<span className="w-3 h-3 rounded-full md:rounded-sm bg-red-400 md:bg-red-100 md:border md:border-red-300 inline-block"/>No lead yet</span>''',
    '''<span className="w-3 h-3 rounded-full md:rounded-sm bg-red-400 md:bg-red-100 md:border md:border-red-300 inline-block"/>No lead yet</span>
              <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded-full md:rounded-sm bg-slate-400 md:bg-slate-100 md:border md:border-slate-300 inline-block"/>Temple closed</span>''')
# side panel
sub('''                {rota.lead && rota.leadConfirmed === false
                  ? <div className="text-xs bg-amber-50''', '''                {closedOn(itineraries, localDay(slot.date)) && !rota.lead ? null
                  : rota.lead && rota.leadConfirmed === false
                  ? <div className="text-xs bg-amber-50''')
# upcoming list
sub('''                            {r.lead
                              ? <span className="text-emerald-600 font-medium">✓ {name(r.lead)}</span>
                              : <span className="text-red-500 font-medium">No lead</span>}''',
'''                            {r.lead
                              ? <span className="text-emerald-600 font-medium">✓ {name(r.lead)}</span>
                              : closedOn(itineraries, localDay(s.date)) ? <span className="text-slate-500 font-medium">🚫 Closed</span>
                              : <span className="text-red-500 font-medium">No lead</span>}''')
# list view
sub('''                        {!(rotas[s.key]||{}).lead && <span className="text-red-500 font-medium">⚠ No lead</span>}''',
'''                        {!(rotas[s.key]||{}).lead && (closedOn(itineraries, localDay(s.date))
                          ? <span className="text-slate-500 font-semibold">🚫 Temple closed</span>
                          : <span className="text-red-500 font-medium">⚠ No lead</span>)}''')
# Rota detail
sub('''              : <p className="text-slate-400 text-sm italic">No lead assigned yet</p>}''',
'''              : closedOn(itineraries, localDay(slot.date)) ? <p className="text-slate-400 text-sm italic">Not needed — temple closed</p>
              : <p className="text-slate-400 text-sm italic">No lead assigned yet</p>}''')

# ── Printed Rota Schedule ──
sub('''  const { rotas = {}, members = [], specials = [], config = {} } = opts;''',
    '''  const { rotas = {}, members = [], specials = [], config = {}, itineraries = [] } = opts;''')
sub('''    const done = new Date(sl.date) < today;
    const lead = r.committee''', '''    const done = new Date(sl.date) < today;
    const closure = closedOn(itineraries, localDay(sl.date));
    if (closure && !r.lead && !r.committee) {   // temple closed: no rota needed
      if (done) counts.done++;
      return "<tr class='" + (done ? "past" : "") + "'><td>" + new Date(sl.date).toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short" })
        + "</td><td>—</td><td class='st'>—</td><td>—</td><td class='st'>—</td><td class='occ'><b>🚫 Temple closed</b>"
        + (closure.title && !/closed/i.test(closure.title) ? " — " + esc(closure.title) : "") + "</td></tr>";
    }
    const lead = r.committee''')
sub('''function MDAssignments({ members, rotas, upRotas, allSlots, showToast, specials, upSpecials, generalOffers=[], upGeneralOffers, config={}, upConfig }) {''',
    '''function MDAssignments({ members, rotas, upRotas, allSlots, showToast, specials, upSpecials, generalOffers=[], upGeneralOffers, config={}, upConfig, itineraries=[] }) {''')
sub('''generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} config={config} upConfig={upConfig}/>''',
    '''generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} config={config} upConfig={upConfig} itineraries={itineraries}/>''')
sub('''printRotaSchedule(schedYear, { rotas, members, specials, config })''', '''printRotaSchedule(schedYear, { rotas, members, specials, config, itineraries })''')

open(p, "w", encoding="utf-8").write(s)
# keep tools/dashboard.jsx in step
dj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx")
t = open(dj, encoding="utf-8").read()
for a, b in DASH:
    if t.count(a) == 1: t = t.replace(a, b)
open(dj, "w", encoding="utf-8").write(t)
print("patched", p)
