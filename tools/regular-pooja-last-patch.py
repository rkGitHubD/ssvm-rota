# Special events: Regular pooja is the last item, "done as usual", no timings (every event day)
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)
sub('''        const regular = dayEvents.length ? { text: REGULAR_POOJA + " is also performed as usual — finishes by " + fmt12(dayEnd) } : null;''',
    '''        const regular = dayEvents.length ? { text: REGULAR_POOJA + " — done as usual" } : null;''')
sub('''                    if (regular) lines.push("🕉 "+regular.text);''', '''                    if (regular) lines.push("• "+regular.text);''')
sub('''{regular && <div className="text-slate-600 pt-0.5 border-t border-orange-200">🕉 {regular.text}</div>}''',
    '''{regular && <div>• <b>{REGULAR_POOJA}</b><span className="text-orange-700"> — done as usual</span></div>}''')
# Temple Schedule card
sub('''title: REGULAR_POOJA + " — as usual", time: "",''', '''title: REGULAR_POOJA + " — done as usual", time: "",''')
sub('''{itin.auto ? itinWhen(itin) + " · finishes by " + fmt12(itin.endTime) : upcoming''', '''{itin.auto ? itinWhen(itin) : upcoming''')
sub('''{itin.auto ? REGULAR_POOJA + " is also performed as usual — finishes by " + fmt12(itin.endTime) + "." : "No order of service yet"}''',
    '''{itin.auto ? REGULAR_POOJA + " — done as usual." : "No order of service yet"}''')
open(p, 'w').write(s)
