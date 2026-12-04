# 1. "Pooja Itinerary" is called "Pooja Schedule" on every screen (data key unchanged).
# 2. Book Pooja: the date is picked from upcoming rota days (Sundays and special
#    days, with the occasion or dated pooja named), never any other day.
# 3. Services: a "Book" button on each service opens Book Pooja with it chosen.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)

# ── 1. Rename ──
sub('"Pooja Itinerary"', '"Pooja Schedule"', 5)   # tab list, default tab, tab icon, tab screen, card fallback title
for a, b in [
    ("Once approved you will be able to see Services and Pooja Itinerary.", "Once approved you will be able to see Services and Pooja Schedule."),
    ('label:"🕉️ Pooja Itinerary", desc:"Service order & timings"', 'label:"🕉️ Pooja Schedule",  desc:"Order of service & timings"'),
    ("// ─── Volunteer: Pooja Itinerary (read-only, published only) ", "// ─── Volunteer: Pooja Schedule (read-only, published only) "),
    ("No itinerary published yet", "No pooja schedule published yet"),
    ("← All Itineraries", "← All Schedules"),
    ('{isNew ? "New Itinerary" : "Edit Itinerary"}', '{isNew ? "New Pooja Schedule" : "Edit Pooja Schedule"}'),
    ("It shows first on the Pooja Itinerary screen until the day has passed.", "It shows first on the Pooja Schedule screen until the day has passed."),
    ("+ Add to Itinerary", "+ Add to Schedule"),
    (">Save Itinerary</button>", ">Save Schedule</button>"),
    ('<h2 className="text-xl font-bold text-slate-800">Pooja Itineraries</h2>', '<h2 className="text-xl font-bold text-slate-800">Pooja Schedules</h2>'),
    ('<p className="font-semibold">No itineraries yet</p>', '<p className="font-semibold">No pooja schedules yet</p>'),
    ("Delete itinerary?", "Delete this pooja schedule?"),
]:
    sub(a, b)

# ── 2 + 3. Book Pooja opens with a service chosen; dates are rota days ──
sub('''function BookPooja({ sevas=[], sponsorships=[], members=[], generalOffers=[], upGeneralOffers, currentUser, config={}, showToast }) {''',
'''// Set by the Services screen's Book button; Book Pooja reads it once when it opens
const BOOK_START = { serviceId: null };
function BookPooja({ sevas=[], sponsorships=[], members=[], generalOffers=[], upGeneralOffers, currentUser, config={}, showToast, specials=[], itineraries=[] }) {''')
sub('''  const [f, setF] = useState(blank);
  const [review, setReview] = useState(false);
  const today = new Date().toISOString().slice(0,10);''',
'''  const [f, setF] = useState(() => { const id = BOOK_START.serviceId; BOOK_START.serviceId = null; return id ? { ...blank, itemKey:"s:" + id } : blank; });
  const [review, setReview] = useState(false);
  const today = localDay(new Date());
  // Bookable days: Sundays and special days from today, up to a year ahead
  const yearOn = new Date(); yearOn.setFullYear(yearOn.getFullYear() + 1); const lastDay = localDay(yearOn);
  const rotaDays = rotaDayRows(new Date().getFullYear(), new Date().getFullYear() + 1, specials)
    .filter(r => r.day >= today && r.day <= lastDay)
    .map(r => { const pj = itineraryOn(itineraries, r.day); const names = [...r.occasions, ...(pj && !r.occasions.includes(pj.title) ? [pj.title] : [])];
      return { day:r.day, label:new Date(r.day + "T12:00:00").toLocaleDateString("en-GB",{ weekday:"short", day:"numeric", month:"short", year:"numeric" }) + (names.length ? " · ⭐ " + names.join(", ") : "") }; });
  const isRotaDay = d => rotaDays.some(r => r.day === d);''')
sub('''const problem = !item ? "Choose a service" : (!f.date && !general) ? "Choose the date" :''',
    '''const problem = !item ? "Choose a service" : (!f.date && !general) ? "Choose the date" : (f.date && !isRotaDay(f.date)) ? "Choose a Sunday or special pooja day" :''')
sub('''          <label className={lbl}>Date {general ? "(optional)" : "*"}<input type="date" min={today} value={f.date} onChange={e=>setF({...f,date:e.target.value})} className={ic}/></label>''',
'''          <label className={lbl}>Date {general ? "(optional)" : "*"}
            <select value={f.date} onChange={e=>setF({...f,date:e.target.value})} className={ic}>
              <option value="">Choose a Sunday or special day…</option>
              {rotaDays.map(r => <option key={r.day} value={r.day}>{r.label}</option>)}
            </select></label>''')
sub('''        {subTab==="Book Pooja"      && <BookPooja sevas={sevas} sponsorships={sponsorships} members={members} generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} currentUser={currentUser} config={config} showToast={showToast}/>}''',
'''        {subTab==="Book Pooja"      && <BookPooja sevas={sevas} sponsorships={sponsorships} members={members} generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} currentUser={currentUser} config={config} showToast={showToast} specials={specials} itineraries={itineraries}/>}''')

# Services: Book button
sub('''        {subTab==="Services"        && <VolunteerServices sevas={sevas}/>}''',
    '''        {subTab==="Services"        && <VolunteerServices sevas={sevas} onBook={id => { BOOK_START.serviceId = id; setTab("Book Pooja"); window.scrollTo(0, 0); }}/>}''')
sub('''function VolunteerServices({ sevas }) {''', '''function VolunteerServices({ sevas, onBook }) {''')
sub('''                <div className="flex-shrink-0 bg-emerald-50 border border-emerald-200 rounded-xl px-3 py-1.5 text-center">
                  <div className="text-lg font-black text-emerald-700">£{sv.charge}</div>
                  <div className="text-xs text-emerald-500">donation</div>
                </div>
              </div>''', '''                <div className="flex-shrink-0 flex flex-col items-stretch gap-2">
                  <div className="bg-emerald-50 border border-emerald-200 rounded-xl px-3 py-1.5 text-center">
                    <div className="text-lg font-black text-emerald-700">£{sv.charge}</div>
                    <div className="text-xs text-emerald-500">donation</div>
                  </div>
                  {onBook && <button onClick={() => onBook(sv.id)} className="bg-orange-500 hover:bg-orange-600 text-white rounded-xl px-3 py-2 text-sm font-bold whitespace-nowrap">🪔 Book</button>}
                </div>
              </div>''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
