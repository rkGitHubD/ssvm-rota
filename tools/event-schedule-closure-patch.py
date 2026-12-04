# "Pooja Schedule" → "Event Schedule", and a "Temple closed" event type.
# An event with kind "closure" must be on a rota day (Sunday or special day).
# Once published: members see it (red) at the top of Event Schedule; the Rota
# Calendar day and its details show "Temple closed"; Book Pooja doesn't offer
# the day; the dashboard leaves it out of unfilled / TBC / unsponsored /
# prasadham counts and marks Next Rota as closed.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:100])
    s = s.replace(old, new)

# ── Rename ───────────────────────────────────────────────────────────────────
sub('"Pooja Schedule"', '"Event Schedule"', 5)
for a, b in [
    ("Once approved you will be able to see Services and Pooja Schedule.", "Once approved you will be able to see Services and Event Schedule."),
    ('label:"🕉️ Pooja Schedule",  desc:"Order of service & timings"', 'label:"🕉️ Event Schedule",  desc:"Poojas, events & closures"'),
    ("// ─── Volunteer: Pooja Schedule (read-only, published only) ", "// ─── Volunteer: Event Schedule (read-only, published only) "),
    ("No pooja schedule published yet", "No events published yet"),
    ('{isNew ? "New Pooja Schedule" : "Edit Pooja Schedule"}', '{isNew ? "New Event" : "Edit Event"}'),
    ("It shows first on the Pooja Schedule screen until the day has passed.", "It shows first on the Event Schedule screen until the day has passed."),
    ('<h2 className="text-xl font-bold text-slate-800">Pooja Schedules</h2>', '<h2 className="text-xl font-bold text-slate-800">Event Schedule</h2>'),
    ('<p className="font-semibold">No pooja schedules yet</p>', '<p className="font-semibold">No events yet</p>'),
    ("Delete this pooja schedule?", "Delete this event?"),
    ("← All Schedules", "← All Events"),
    (">Save Schedule</button>", ">Save Event</button>"),
    ('Date (for a one-off pooja)', 'Date (for a one-off event)'),
]:
    sub(a, b)

# ── Helpers: closures ────────────────────────────────────────────────────────
sub('''// Published itinerary set for a date ("YYYY-MM-DD"), if any
const itineraryOn = (itineraries, day) => (itineraries || []).find(it => it.published && it.date && it.date === day) || null;''',
'''// Published event set for a date ("YYYY-MM-DD"), if any; a temple closure wins
const isClosure = it => !!it && it.kind === "closure";
const closedOn = (itineraries, day) => (itineraries || []).find(it => it.published && isClosure(it) && it.date === day) || null;
const itineraryOn = (itineraries, day) => closedOn(itineraries, day) || (itineraries || []).find(it => it.published && it.date && it.date === day) || null;''')

sub('''function DayPooja({ itinerary, compact = false }) {
  if (!itinerary) return null;''', '''function DayPooja({ itinerary, compact = false }) {
  if (!itinerary) return null;
  if (isClosure(itinerary)) {
    if (compact) return <div className="text-xs bg-red-50 border border-red-200 text-red-700 rounded-lg px-3 py-2 mb-2 font-bold">🚫 Temple closed{itinerary.title ? " — " + itinerary.title : ""}</div>;
    return (
      <div className="bg-red-50 border border-red-200 rounded-2xl px-4 py-3">
        <div className="text-xs font-bold text-red-700 uppercase tracking-wider">🚫 Temple closed this day</div>
        <div className="font-bold text-slate-800 mt-0.5">{itinerary.title}</div>
        <div className="text-xs text-slate-600">{itinWhen(itinerary)}</div>
        {itinerary.description ? <div className="text-xs text-slate-600 mt-1">{itinerary.description}</div> : null}
      </div>
    );
  }''')

# ── Volunteer card: closure styling ──────────────────────────────────────────
sub('''    <div className={"bg-white rounded-2xl border shadow-sm overflow-hidden " + (upcoming ? "border-orange-200" : "border-slate-200")}>
      <button onClick={() => setOpen(!open)} className={"w-full px-4 py-3 flex items-center gap-3 text-left " + (upcoming ? "bg-orange-50" : "bg-indigo-50")}>
        <span className="text-xl flex-shrink-0">{upcoming ? "🪔" : "🕉"}</span>
        <div className="flex-1 min-w-0">
          <div className="font-bold text-slate-800 truncate">{itin.title || "Event Schedule"}</div>
          <div className="text-xs text-slate-500 truncate">{upcoming ? itinWhen(itin) : (itin.time ? "Starts " + itin.time + " · " : "") + items.length + " items"}</div>''',
'''    <div className={"bg-white rounded-2xl border shadow-sm overflow-hidden " + (closed ? "border-red-200" : upcoming ? "border-orange-200" : "border-slate-200")}>
      <button onClick={() => setOpen(!open)} className={"w-full px-4 py-3 flex items-center gap-3 text-left " + (closed ? "bg-red-50" : upcoming ? "bg-orange-50" : "bg-indigo-50")}>
        <span className="text-xl flex-shrink-0">{closed ? "🚫" : upcoming ? "🪔" : "🕉"}</span>
        <div className="flex-1 min-w-0">
          {closed && <div className="text-[11px] font-bold text-red-700 uppercase tracking-wider">Temple closed</div>}
          <div className="font-bold text-slate-800 truncate">{itin.title || "Event"}</div>
          <div className="text-xs text-slate-500 truncate">{upcoming ? itinWhen(itin) : (itin.time ? "Starts " + itin.time + " · " : "") + items.length + " items"}</div>''')
sub('''function ItineraryCard({ itin, upcoming }) {
  const [open, setOpen] = useState(false);
  const items = itin.items || [];''', '''function ItineraryCard({ itin, upcoming }) {
  const [open, setOpen] = useState(false);
  const closed = isClosure(itin);
  const items = closed ? [] : itin.items || [];''')
sub('''          {items.length === 0 && <div className="px-5 py-4 text-sm text-slate-400">No order of service yet</div>}''',
    '''          {items.length === 0 && !closed && <div className="px-5 py-4 text-sm text-slate-400">No order of service yet</div>}
          {closed && !itin.description && <div className="px-5 py-4 text-sm text-slate-600">The temple is closed on this day — no pooja or rota.</div>}''')

# ── Editor: type, rules, list chip ───────────────────────────────────────────
sub('''  var [formTime,   setFormTime]   = useState("");''', '''  var [formTime,   setFormTime]   = useState("");
  var [formKind,   setFormKind]   = useState("");   // "" = pooja / event, "closure" = temple closed''')
sub('''setFormDate(""); setFormTime("");
    setItems([]);''', '''setFormDate(""); setFormTime(""); setFormKind("");
    setItems([]);''')
sub('''setFormDate(itin.date||""); setFormTime(itin.time||"");
    setItems(itin.items||[]);''', '''setFormDate(itin.date||""); setFormTime(itin.time||""); setFormKind(itin.kind||"");
    setItems(itin.items||[]);''')
sub('''    if (formTime && !formDate) { showToast("Choose the date for this pooja, or clear the time","error"); return; }
    var prev = list.find(function(x){ return x.id === formId; }) || {};''',
'''    if (formTime && !formDate) { showToast("Choose the date for this pooja, or clear the time","error"); return; }
    var closure = formKind === "closure";
    if (closure && !formDate) { showToast("Choose the rota day the temple is closed","error"); return; }
    if (closure && !(new Date(formDate + "T12:00:00").getDay() === 0 || specials.some(function(sp){ return localDay(sp.date) === formDate; })))
      { showToast("A closure is for a rota day — choose a Sunday or a special day","error"); return; }
    var prev = list.find(function(x){ return x.id === formId; }) || {};''')
sub('''    var updated = { id:formId, title:formTitle.trim(), description:formDesc, items:items, published:formPub, date:formDate, time:formTime, specialKey:specialKey };''',
    '''    var updated = { id:formId, title:formTitle.trim(), description:formDesc, items: closure ? [] : items, published:formPub, date:formDate, time: closure ? "" : formTime, specialKey:specialKey, kind: closure ? "closure" : "" };''')
sub('''    showToast((formPub ? "Saved & published" : "Saved as draft") + note + (clash ? " — note: \\"" + clash.title + "\\" is also set for this date" : ""));''',
    '''    showToast((formPub ? "Saved & published" : "Saved as draft") + note + (clash && !closure && !isClosure(clash) ? " — note: \\"" + clash.title + "\\" is also set for this date" : ""));''')

# Type picker above the title
sub('''          <div>
            <label className="text-xs font-semibold text-slate-500 block mb-1">Title *</label>
            <input value={formTitle} onChange={function(e){setFormTitle(e.target.value);}}
              placeholder="e.g. Sunday Pooja — Order of Service"''',
'''          <div className="flex bg-slate-100 rounded-xl p-1 gap-1">
            {[["","🕉 Pooja / event"],["closure","🚫 Temple closed"]].map(function(k){ return (
              <button key={k[0]} onClick={function(){ setFormKind(k[0]); if (k[0]) setFormTime(""); }}
                className={"flex-1 py-2 rounded-lg text-sm font-semibold " + (formKind===k[0] ? (k[0] ? "bg-red-600 text-white shadow-sm" : "bg-white text-indigo-700 shadow-sm") : "text-slate-500")}>{k[1]}</button>); })}
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500 block mb-1">Title *</label>
            <input value={formTitle} onChange={function(e){setFormTitle(e.target.value);}}
              placeholder={formKind==="closure" ? "e.g. Temple closed — Christmas Day" : "e.g. Sunday Pooja — Order of Service"}''')

# Date/time + hint for closures
sub('''              <label className="text-xs font-semibold text-slate-500 block mb-1">Date (for a one-off event)</label>''',
    '''              <label className="text-xs font-semibold text-slate-500 block mb-1">{formKind==="closure" ? "Rota day closed *" : "Date (for a one-off event)"}</label>''')
sub('''            <div>
              <label className="text-xs font-semibold text-slate-500 block mb-1">Start time</label>''',
    '''            <div className={formKind==="closure" ? "invisible" : ""}>
              <label className="text-xs font-semibold text-slate-500 block mb-1">Start time</label>''')
sub('''          <p className="text-xs text-slate-400 -mt-2">{formDate
            ? "This pooja replaces''', '''          <p className="text-xs text-slate-400 -mt-2">{formKind==="closure"
            ? "Members see the closure on the Event Schedule once published. The day shows as closed in the Rota Calendar, isn't offered for Pooja bookings and isn't counted as unfilled on the dashboard."
            : formDate
            ? "This pooja replaces''')
# hide Order of Service for closures
sub('''        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="px-5 py-3 border-b border-slate-100 bg-slate-50 font-semibold text-slate-700 text-sm">Order of Service ({items.length} items)</div>''',
'''        {formKind !== "closure" && <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="px-5 py-3 border-b border-slate-100 bg-slate-50 font-semibold text-slate-700 text-sm">Order of Service ({items.length} items)</div>''')
sub('''              + Add to Schedule
            </button>
          </div>
        </div>''', '''              + Add to Schedule
            </button>
          </div>
        </div>}''')

# Admin list: closure chip
sub('''              <div key={itin.id} className={"bg-white rounded-2xl border shadow-sm p-4 " + (itin.date && !past ? "border-orange-200" : "border-slate-200") + (past ? " opacity-70" : "")}>''',
    '''              <div key={itin.id} className={"bg-white rounded-2xl border shadow-sm p-4 " + (isClosure(itin) && !past ? "border-red-200" : itin.date && !past ? "border-orange-200" : "border-slate-200") + (past ? " opacity-70" : "")}>''')
sub('''                    {itin.date
                      ? <p className="text-xs font-semibold mt-0.5 text-orange-700">🪔 {itinWhen(itin)}{past ? " · past" : ""}</p>''',
'''                    {isClosure(itin)
                      ? <p className="text-xs font-semibold mt-0.5 text-red-700">🚫 Temple closed · {itinWhen(itin)}{past ? " · past" : ""}</p>
                      : itin.date
                      ? <p className="text-xs font-semibold mt-0.5 text-orange-700">🪔 {itinWhen(itin)}{past ? " · past" : ""}</p>''')
sub('''                    <p className="text-xs text-slate-400 mt-1">{(itin.items||[]).length} items</p>
                  </div>''', '''                    {!isClosure(itin) && <p className="text-xs text-slate-400 mt-1">{(itin.items||[]).length} items</p>}
                  </div>''')

# ── Book Pooja: closed days aren't offered ───────────────────────────────────
sub('''    .filter(r => r.day >= today && r.day <= lastDay)
    .map(r => { const pj = itineraryOn(itineraries, r.day);''',
'''    .filter(r => r.day >= today && r.day <= lastDay && !closedOn(itineraries, r.day))
    .map(r => { const pj = itineraryOn(itineraries, r.day);''')

# ── Dashboard ────────────────────────────────────────────────────────────────
def dash(t):
    for a, b in [
        ('''generalOffers=[], hundi=[], budgets=[], cashInHand={} }) {''', '''generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[] }) {'''),
        ('''  const upcoming = allSlots.filter(s => { const d = new Date(s.date); return d >= today && d <= horizon; });''',
         '''  const isClosed = s => !!closedOn(itineraries, ymdOf(s.date));   // temple closed that day: not counted
  const upcoming = allSlots.filter(s => { const d = new Date(s.date); return d >= today && d <= horizon && !isClosed(s); });'''),
        ('''  const next8 = allSlots.filter(s => new Date(s.date) >= today).slice(0, 8);''',
         '''  const next8 = allSlots.filter(s => new Date(s.date) >= today && !isClosed(s)).slice(0, 8);'''),
    ]:
        assert t.count(a) == 1, a[:80]
        t = t.replace(a, b)
    return t
s = dash(s)
sub('''                  {!lead && <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full font-semibold">⚠ No lead</span>}''',
    '''                  {closedOn(itineraries, nextDateStr) ? <span className="text-xs bg-red-600 text-white px-2 py-0.5 rounded-full font-bold">🚫 Temple closed</span>
                    : !lead && <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full font-semibold">⚠ No lead</span>}''')
a = s.index('{subTab==="Dashboard"    && <Dashboard ')
b = s.index("/>}", a)
s = s[:a] + s[a:b] + " itineraries={itineraries}" + s[b:]

open(p, "w", encoding="utf-8").write(s)
# keep tools/dashboard.jsx in step
dj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx")
t = open(dj, encoding="utf-8").read()
if "closedOn(itineraries" not in t:
    t = dash(t)
    t = t.replace('''                  {!lead && <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full font-semibold">⚠ No lead</span>}''',
                  '''                  {closedOn(itineraries, nextDateStr) ? <span className="text-xs bg-red-600 text-white px-2 py-0.5 rounded-full font-bold">🚫 Temple closed</span>
                    : !lead && <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full font-semibold">⚠ No lead</span>}''')
    open(dj, "w", encoding="utf-8").write(t)
print("patched", p)
