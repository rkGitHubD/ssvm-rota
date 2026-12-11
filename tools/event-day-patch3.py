# Event days: timings = earliest start to latest end, at least the closing time (8pm);
# Regular pooja: "also performed as usual", finish time only
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)

# Dashboard
sub('''        const regular = dayEvents.length && evLast && evLast < closeT ? { title: REGULAR_POOJA, time: fmt12(evLast) + "–" + fmt12(closeT) } : null;''',
    '''        const dayEnd = evLast && evLast > closeT ? evLast : closeT;   // the day finishes by closing time, or later if an event runs on
        const regular = dayEvents.length ? { text: REGULAR_POOJA + " is also performed as usual — finishes by " + fmt12(dayEnd) } : null;''')
sub('''        const endT = evFirst ? evLast : usualEnd;''', '''        const endT = evFirst ? dayEnd : usualEnd;''')
sub('''                    if (regular) lines.push("🕉 "+regular.title+" "+regular.time);''', '''                    if (regular) lines.push("🕉 "+regular.text);''')
sub('''{regular && <div className="text-slate-600 pt-0.5 border-t border-orange-200">🕉 {regular.title} · {regular.time}</div>}''',
    '''{regular && <div className="text-slate-600 pt-0.5 border-t border-orange-200">🕉 {regular.text}</div>}''')

# Temple Schedule: Regular pooja card on every event day, finish time only
sub('''    if (last && last < closeT) upcoming.push({ id: it.date + "-regular", date: it.date, title: REGULAR_POOJA, time: last, endTime: closeT, items: [], auto: true });''',
    '''    if (same.length) upcoming.push({ id: it.date + "-regular", date: it.date, title: REGULAR_POOJA + " — as usual", time: "", endTime: last && last > closeT ? last : closeT, items: [], auto: true });''')
sub('''          <div className="text-xs text-slate-500 truncate">{upcoming ? itinWhen(itin) :''',
    '''          <div className="text-xs text-slate-500 truncate">{itin.auto ? itinWhen(itin) + " · finishes by " + fmt12(itin.endTime) : upcoming ? itinWhen(itin) :''')
sub('''{itin.auto ? "Regular pooja until the temple closes" : "No order of service yet"}''',
    '''{itin.auto ? REGULAR_POOJA + " is also performed as usual — finishes by " + fmt12(itin.endTime) + "." : "No order of service yet"}''')

# Editor wording
sub('''The temple closes at " + fmt12(closeT) + " — if the events finish earlier, \\u201c" + REGULAR_POOJA + "\\u201d fills the rest of the day."''',
    '''The temple closes at " + fmt12(closeT) + " — the day finishes by then (or later if an event runs on), with " + REGULAR_POOJA + " also performed as usual."''')
sub('''{chk.early && <span className="text-amber-700"> · {REGULAR_POOJA} {fmt12(chk.last)}–{fmt12(closeT)}</span>}''',
    '''{chk.early && <span className="text-amber-700"> · finishes by {fmt12(closeT)} with {REGULAR_POOJA} as usual</span>}''')
sub('''If you save as it is, the schedule and WhatsApp message show <b>{REGULAR_POOJA} {fmt12(chk.last)}–{fmt12(closeT)}</b>.</div>''',
    '''If you save as it is, the day still finishes by <b>{fmt12(closeT)}</b>, with {REGULAR_POOJA} performed as usual.</div>''')
sub('''Save — {REGULAR_POOJA} until {fmt12(closeT)}</button>''', '''Save — finish by {fmt12(closeT)}</button>''')
sub('''      + (!closure && formDate && chk.early ? " · Regular pooja " + fmt12(chk.last) + "–" + fmt12(closeT) : ""));''',
    '''      + (!closure && formDate && chk.early ? " · finishes by " + fmt12(closeT) : ""));''')
open(p, 'w').write(s)
