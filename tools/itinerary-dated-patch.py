# Dated pooja itineraries.
# An itinerary can have a date (YYYY-MM-DD) and a start time (HH:MM). A published
# dated itinerary replaces the regular pooja on that day: the Rota Calendar day
# and the rota day's details show it. If the date is not a rota day (Sundays and
# special occasions), saving adds a special occasion for it (its key is kept in
# itin.specialKey; it is moved or removed with the itinerary while nobody is
# assigned to it).
# Pooja Itinerary screen: upcoming dated poojas first ("Coming up"), regular
# ones below; every itinerary folds and starts closed. Past dated ones are hidden.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)

# ── Shared helpers + the volunteer screen ─────────────────────────────────────
i = s.index("function VolunteerItinerary({ itineraries }) {")
j = s.index("function MDItinerary(")
s = s[:i] + r'''// Published itinerary set for a date ("YYYY-MM-DD"), if any
const itineraryOn = (itineraries, day) => (itineraries || []).find(it => it.published && it.date && it.date === day) || null;
const itinWhen = it => it && it.date
  ? new Date(it.date + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short", year:"numeric" }) + (it.time ? " · " + it.time : "")
  : "";

// A rota day showing its dated pooja (Rota Calendar day, rota day details)
function DayPooja({ itinerary, compact = false }) {
  if (!itinerary) return null;
  if (compact) return <div className="text-xs text-orange-700 font-semibold mb-2">🕉 Pooja: {itinerary.title}{itinerary.time ? " · " + itinerary.time : ""}</div>;
  return (
    <div className="bg-orange-50 border border-orange-200 rounded-2xl px-4 py-3">
      <div className="text-xs font-bold text-orange-700 uppercase tracking-wider">🕉 Pooja this day</div>
      <div className="font-bold text-slate-800 mt-0.5">{itinerary.title}</div>
      <div className="text-xs text-slate-600">{itinWhen(itinerary)}{(itinerary.items||[]).length ? " · " + itinerary.items.length + (itinerary.items.length === 1 ? " item" : " items") + " in the order of service" : ""}</div>
      {itinerary.description ? <div className="text-xs text-slate-500 mt-1">{itinerary.description}</div> : null}
    </div>
  );
}

function ItineraryCard({ itin, upcoming }) {
  const [open, setOpen] = useState(false);
  const items = itin.items || [];
  return (
    <div className={"bg-white rounded-2xl border shadow-sm overflow-hidden " + (upcoming ? "border-orange-200" : "border-slate-200")}>
      <button onClick={() => setOpen(!open)} className={"w-full px-4 py-3 flex items-center gap-3 text-left " + (upcoming ? "bg-orange-50" : "bg-indigo-50")}>
        <span className="text-xl flex-shrink-0">{upcoming ? "🪔" : "🕉"}</span>
        <div className="flex-1 min-w-0">
          <div className="font-bold text-slate-800 truncate">{itin.title || "Pooja Itinerary"}</div>
          <div className="text-xs text-slate-500 truncate">{upcoming ? itinWhen(itin) : (itin.time ? "Starts " + itin.time + " · " : "") + items.length + (items.length === 1 ? " item" : " items")}</div>
        </div>
        <span className={"text-xs font-bold px-3 py-1.5 rounded-lg whitespace-nowrap flex-shrink-0 " + (open ? "bg-white text-slate-600" : "bg-indigo-600 text-white")}>{open ? "Hide ▲" : "Show ▼"}</span>
      </button>
      {open && <>
        {itin.description ? <p className="px-5 pt-3 text-xs text-slate-500">{itin.description}</p> : null}
        <div className="divide-y divide-slate-100">
          {items.length === 0 && <div className="px-5 py-4 text-sm text-slate-400">No order of service yet</div>}
          {items.map((item, idx) => (
            <div key={idx} className="px-5 py-3 flex items-start gap-4">
              <div className="flex-shrink-0 w-7 h-7 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xs font-bold mt-0.5">{idx+1}</div>
              <div className="flex-1 min-w-0">
                <div className="font-semibold text-slate-800 text-sm">{item.name}</div>
                <div className="text-xs text-slate-400 mt-0.5">
                  {item.time ? <span className="mr-3">{item.time}</span> : null}
                  {item.notes ? <span>{item.notes}</span> : null}
                </div>
              </div>
            </div>
          ))}
        </div>
      </>}
    </div>
  );
}

function VolunteerItinerary({ itineraries }) {
  const today = localDay(new Date());
  const published = (itineraries || []).filter(it => it.published);
  const upcoming = published.filter(it => it.date && it.date >= today).sort((a, b) => (a.date + (a.time||"")).localeCompare(b.date + (b.time||"")));
  const regular = published.filter(it => !it.date);
  if (upcoming.length + regular.length === 0) {
    return (
      <div className="space-y-4 max-w-2xl">
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-slate-400">
          <div className="text-4xl mb-3">🕉</div>
          <p className="font-semibold">No itinerary published yet</p>
        </div>
      </div>
    );
  }
  return (
    <div className="space-y-5 max-w-2xl">
      {upcoming.length > 0 && (
        <div className="space-y-2.5">
          <h3 className="text-xs font-bold text-orange-700 uppercase tracking-wider px-1">🆕 Coming up · {upcoming.length}</h3>
          {upcoming.map(it => <ItineraryCard key={it.id} itin={it} upcoming/>)}
        </div>
      )}
      {regular.length > 0 && (
        <div className="space-y-2.5">
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider px-1">Regular pooja · {regular.length}</h3>
          {regular.map(it => <ItineraryCard key={it.id} itin={it}/>)}
        </div>
      )}
    </div>
  );
}

''' + s[j:]

# ── Master Data editor: date + time, special day, sorted list ────────────────
sub('''function MDItinerary({ itineraries, upItineraries, showToast }) {''',
    '''function MDItinerary({ itineraries, upItineraries, showToast, specials=[], upSpecials, rotas={} }) {''')
sub('''  var [formId,     setFormId]     = useState("");''', '''  var [formId,     setFormId]     = useState("");
  var [formDate,   setFormDate]   = useState("");
  var [formTime,   setFormTime]   = useState("");''')
sub('''    setFormId(id); setFormTitle(""); setFormDesc(""); setFormPub(false);''',
    '''    setFormId(id); setFormTitle(""); setFormDesc(""); setFormPub(false); setFormDate(""); setFormTime("");''')
sub('''    setFormId(itin.id); setFormTitle(itin.title||""); setFormDesc(itin.description||""); setFormPub(!!itin.published);''',
    '''    setFormId(itin.id); setFormTitle(itin.title||""); setFormDesc(itin.description||""); setFormPub(!!itin.published); setFormDate(itin.date||""); setFormTime(itin.time||"");''')

sub('''  var save = function() {
    if (!formTitle.trim()) { showToast("Title is required","error"); return; }
    var updated = { id:formId, title:formTitle.trim(), description:formDesc, items:items, published:formPub };
    var others = list.filter(function(x){ return x.id !== formId; });
    saveList([...others, updated]);
    showToast(formPub ? "Saved & published" : "Saved as draft");
    setEditId(null);
  };

  var doDelete = function(id) {
    saveList(list.filter(function(x){ return x.id !== id; }));
    showToast("Deleted"); setConfirmDel(null);
    if (editId === id) setEditId(null);
  };''', '''  // A special occasion this itinerary added can be moved or removed while nobody is assigned to it
  var isFree = function(key) { var r = rotas[key] || {}; return !r.lead && !r.committee && !(r.secondary||[]).length && !(r.primary||[]).length; };
  var save = function() {
    if (!formTitle.trim()) { showToast("Title is required","error"); return; }
    if (formTime && !formDate) { showToast("Choose the date for this pooja, or clear the time","error"); return; }
    var prev = list.find(function(x){ return x.id === formId; }) || {};
    var specialKey = prev.specialKey || "";
    var own = specialKey ? specials.find(function(sp){ return sp.key === specialKey; }) : null;
    var rotaDay = formDate && (new Date(formDate + "T12:00:00").getDay() === 0
      || specials.some(function(sp){ return sp.key !== specialKey && localDay(sp.date) === formDate; }));
    var nextSpecials = null, note = "";
    if (formDate && !rotaDay) {
      if (own) nextSpecials = specials.map(function(sp){ return sp.key === specialKey ? { ...sp, label:formTitle.trim(), date:new Date(formDate + "T12:00:00") } : sp; });
      else { specialKey = uid(); nextSpecials = [...specials, { key:specialKey, label:formTitle.trim(), date:new Date(formDate + "T12:00:00"), isSpecial:true, tag:"Pooja" }]; note = " · added to the Rota Calendar as a special day"; }
    } else if (own) {
      if (isFree(specialKey)) nextSpecials = specials.filter(function(sp){ return sp.key !== specialKey; });
      specialKey = "";
    }
    if (nextSpecials && upSpecials) upSpecials(nextSpecials);
    var clash = formDate && formPub ? list.find(function(x){ return x.id !== formId && x.published && x.date === formDate; }) : null;
    var updated = { id:formId, title:formTitle.trim(), description:formDesc, items:items, published:formPub, date:formDate, time:formTime, specialKey:specialKey };
    var others = list.filter(function(x){ return x.id !== formId; });
    saveList([...others, updated]);
    showToast((formPub ? "Saved & published" : "Saved as draft") + note + (clash ? " — note: \\"" + clash.title + "\\" is also set for this date" : ""));
    setEditId(null);
  };

  var doDelete = function(id) {
    var it = list.find(function(x){ return x.id === id; }) || {};
    if (it.specialKey && upSpecials && specials.some(function(sp){ return sp.key === it.specialKey; }) && isFree(it.specialKey))
      upSpecials(specials.filter(function(sp){ return sp.key !== it.specialKey; }));
    saveList(list.filter(function(x){ return x.id !== id; }));
    showToast("Deleted"); setConfirmDel(null);
    if (editId === id) setEditId(null);
  };''')

# Date / time inputs in the form, under the description
sub('''          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={formPub} onChange={function(e){setFormPub(e.target.checked);}} className="accent-emerald-600"/>''',
'''          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs font-semibold text-slate-500 block mb-1">Date (for a one-off pooja)</label>
              <input type="date" value={formDate} onChange={function(e){setFormDate(e.target.value);}}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"/>
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-500 block mb-1">Start time</label>
              <input type="time" value={formTime} onChange={function(e){setFormTime(e.target.value);}}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"/>
            </div>
          </div>
          <p className="text-xs text-slate-400 -mt-2">{formDate
            ? "This pooja replaces the regular one on that day in the Rota Calendar" + (new Date(formDate + "T12:00:00").getDay() === 0 || specials.some(function(sp){ return localDay(sp.date) === formDate; }) ? "." : ". It isn't a rota day, so it will be added as a special day.") + " It shows first on the Pooja Itinerary screen until the day has passed."
            : "Leave the date empty for the regular pooja."}
            {formDate && <button onClick={function(){ setFormDate(""); setFormTime(""); }} className="ml-1 text-indigo-600 underline">Clear date</button>}</p>
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={formPub} onChange={function(e){setFormPub(e.target.checked);}} className="accent-emerald-600"/>''')

# List: upcoming dated first, then regular, then past; date chip on each card
sub('''          {list.map(function(itin) {
            return (
              <div key={itin.id} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4">''',
'''          {list.slice().sort(function(a, b) {
              var today = localDay(new Date());
              var rank = function(x){ return !x.date ? 1 : x.date >= today ? 0 : 2; };
              return rank(a) - rank(b) || (rank(a) === 2 ? (b.date||"").localeCompare(a.date||"") : (a.date||"").localeCompare(b.date||""));
            }).map(function(itin) {
            var past = itin.date && itin.date < localDay(new Date());
            return (
              <div key={itin.id} className={"bg-white rounded-2xl border shadow-sm p-4 " + (itin.date && !past ? "border-orange-200" : "border-slate-200") + (past ? " opacity-70" : "")}>''')
sub('''                    {itin.description ? <p className="text-xs text-slate-400 mt-0.5">{itin.description}</p> : null}
                    <p className="text-xs text-slate-400 mt-1">{(itin.items||[]).length} items</p>''',
'''                    {itin.date
                      ? <p className="text-xs font-semibold mt-0.5 text-orange-700">🪔 {itinWhen(itin)}{past ? " · past" : ""}</p>
                      : <p className="text-xs font-semibold mt-0.5 text-indigo-600">🕉 Regular pooja{itin.time ? " · " + itin.time : ""}</p>}
                    {itin.description ? <p className="text-xs text-slate-400 mt-0.5">{itin.description}</p> : null}
                    <p className="text-xs text-slate-400 mt-1">{(itin.items||[]).length} items</p>''')

sub('''<MDItinerary    itineraries={itineraries} upItineraries={upItineraries} showToast={showToast}/>''',
    '''<MDItinerary    itineraries={itineraries} upItineraries={upItineraries} showToast={showToast} specials={specials} upSpecials={upSpecials} rotas={rotas}/>''')

# ── Thread itineraries to the Rota Calendar and rota day details ─────────────
sub('''function RotaCalendarWithSettings({ allSlots, rotas, upRotas, members, activities, config, upConfig, specials, upSpecials, showToast, isAdmin, isRotaLead, currentUser, priests, prasadham }) {''',
    '''function RotaCalendarWithSettings({ allSlots, rotas, upRotas, members, activities, config, upConfig, specials, upSpecials, showToast, isAdmin, isRotaLead, currentUser, priests, prasadham, itineraries=[] }) {''')
sub('''defaultView="calendar", priests=[], prasadham=[] }) {''', '''defaultView="calendar", priests=[], prasadham=[], itineraries=[] }) {''')
sub('''function RotaDetail({ slot, rota, members, activities, config, onSave, onRemove, showToast, isAdmin=false, isRotaLead=false, currentUser=null, priests=[], prasadham=[] }) {''',
    '''function RotaDetail({ slot, rota, members, activities, config, onSave, onRemove, showToast, isAdmin=false, isRotaLead=false, currentUser=null, priests=[], prasadham=[], itineraries=[] }) {''')
# three places pass priests/prasadham down: the wrapper, and RotaCalendar's two RotaDetail uses
n = s.count("priests={priests} prasadham={prasadham}/>")
assert n >= 4, n
k = s.index("function RotaCalendarWithSettings(")
e = s.index("function RotaDetail(")
seg = s[k:e].replace("priests={priests} prasadham={prasadham}/>", "priests={priests} prasadham={prasadham} itineraries={itineraries}/>")
s = s[:k] + seg + s[e:]
# App → wrapper
a = s.index('{subTab==="Rota Calendar"&& <RotaCalendarWithSettings ')
b = s.index("/>}", a)
assert "prasadham={prasadham}" in s[a:b]
s = s[:a] + s[a:b] + " itineraries={itineraries}" + s[b:]

# Calendar day panel
sub('''                {rota.prasadhamId && (prasadham.find(p => p.id === rota.prasadhamId) || {}).name && (
                  <div className="text-xs text-amber-700 font-semibold mb-2">🍛 Prasadham: {prasadham.find(p => p.id === rota.prasadhamId).name}</div>
                )}''', '''                {rota.prasadhamId && (prasadham.find(p => p.id === rota.prasadhamId) || {}).name && (
                  <div className="text-xs text-amber-700 font-semibold mb-2">🍛 Prasadham: {prasadham.find(p => p.id === rota.prasadhamId).name}</div>
                )}
                <DayPooja compact itinerary={itineraryOn(itineraries, localDay(slot.date))}/>''')

# Rota day details: both the read-only and the editing views
sub('''    return (
      <div className="space-y-4 fade-in">

        {/* Slot header */}''', '''    return (
      <div className="space-y-4 fade-in">
        <DayPooja itinerary={itineraryOn(itineraries, localDay(slot.date))}/>

        {/* Slot header */}''')
sub('''  return (
    <div className="space-y-5 fade-in">
      {/* Header */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-slate-800">{slot.isSpecial?"⭐ ":"📅 "}{slot.label}</h2>''',
'''  return (
    <div className="space-y-5 fade-in">
      <DayPooja itinerary={itineraryOn(itineraries, localDay(slot.date))}/>
      {/* Header */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-slate-800">{slot.isSpecial?"⭐ ":"📅 "}{slot.label}</h2>''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
