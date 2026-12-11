# Event days: when the events end before the temple closes (config.closeTime, default 8pm),
# fill the rest with "Regular pooja" until closing time (dashboard, WhatsApp text, Temple Schedule)
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)

sub('const poojaEnd = (start, config, end) => {',
'''const templeClose = config => pad5((config || {}).closeTime) || "20:00";   // temple closing time on event days
const REGULAR_POOJA = "Regular pooja";
const poojaEnd = (start, config, end) => {''')

# Settings: closing time
sub('''            <Field label="Rota Year"         type="number" value={form.year}     onChange={v=>setForm({...form,year:Number(v)})}/>
          </div>''', '''            <Field label="Rota Year"         type="number" value={form.year}     onChange={v=>setForm({...form,year:Number(v)})}/>
          </div>
          <div>
            <Field label="Temple closing time (event days)" type="time" value={form.closeTime||"20:00"} onChange={v=>setForm({...form,closeTime:v})}/>
            <p className="text-xs text-slate-400 mt-1">If a day's events finish earlier, the schedule and WhatsApp message show "{REGULAR_POOJA}" until this time.</p>
          </div>''')

# Dashboard: add the Regular pooja to the day's events
sub('''          .concat(specialNames.filter(n => !evTitles.includes(n.trim().toLowerCase())).map(n => ({ title: n, time: "", items: [] })));
        const multiEvents = events.length > 1;''',
'''          .concat(specialNames.filter(n => !evTitles.includes(n.trim().toLowerCase())).map(n => ({ title: n, time: "", items: [] })));
        // Events finishing before the temple closes: Regular pooja until closing time
        const evLast = events.map(e => e.en || "").reduce((a, b) => (b > a ? b : a), "");
        const closeT = templeClose(config);
        if (dayEvents.length && evLast && evLast < closeT)
          events.push({ title: REGULAR_POOJA, st: evLast, en: closeT, time: fmt12(evLast) + "–" + fmt12(closeT), items: [], auto: true });
        const multiEvents = events.length > 1;''')
sub('''        const poojaTitle = multiEvents ? events.map(e => e.title).join(" · ")''', '''        const poojaTitle = multiEvents ? events.filter(e => !e.auto).map(e => e.title).join(" · ")''')

# Temple Schedule: a Regular pooja card after each event day's last event
sub('''function VolunteerItinerary({ itineraries }) {
  const today = localDay(new Date());
  const published = (itineraries || []).filter(it => it.published);
  const upcoming = published.filter(it => it.date && it.date >= today).sort((a, b) => (a.date + (a.time||"")).localeCompare(b.date + (b.time||"")));''',
'''function VolunteerItinerary({ itineraries, config = {} }) {
  const today = localDay(new Date());
  const published = (itineraries || []).filter(it => it.published);
  const evStart = it => it.time || ((it.items || []).find(x => x.time) || {}).time || "";
  const dated = published.filter(it => it.date && it.date >= today).sort((a, b) => (a.date + (pad5(evStart(a)) || "99")).localeCompare(b.date + (pad5(evStart(b)) || "99")));
  // Each event day: Regular pooja from the last event's end until the temple closes
  const closeT = templeClose(config), upcoming = [];
  dated.forEach((it, i) => { upcoming.push(it);
    if (isClosure(it) || (dated[i + 1] && dated[i + 1].date === it.date)) return;
    const same = dated.filter(x => x.date === it.date && !isClosure(x));
    if (same.length !== dated.filter(x => x.date === it.date).length) return;   // closed that day
    const last = same.map(x => evStart(x) ? poojaEnd(evStart(x), config, x.endTime) : "").reduce((a, b) => (b > a ? b : a), "");
    if (last && last < closeT) upcoming.push({ id: it.date + "-regular", date: it.date, title: REGULAR_POOJA, time: last, endTime: closeT, items: [], auto: true });
  });''')
sub('''          {items.length === 0 && !closed && <div className="px-5 py-4 text-sm text-slate-400">No order of service yet</div>}''',
'''          {items.length === 0 && !closed && <div className="px-5 py-4 text-sm text-slate-400">{itin.auto ? "Regular pooja until the temple closes" : "No order of service yet"}</div>}''')
sub('''{subTab==="Temple Schedule" && <VolunteerItinerary itineraries={itineraries}/>}''', '''{subTab==="Temple Schedule" && <VolunteerItinerary itineraries={itineraries} config={config}/>}''')
sub('''{tab === "Temple Schedule" && <VolunteerItinerary itineraries={data.itineraries}/>}''', '''{tab === "Temple Schedule" && <VolunteerItinerary itineraries={data.itineraries} config={data.config || {}}/>}''')
open(p, 'w').write(s)
