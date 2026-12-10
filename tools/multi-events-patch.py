# Dashboard Next Rota: show every published event on that day (card and WhatsApp text)
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:80], s.count(old)); s = s.replace(old, new)

sub('''        const specialNames = allSlots.filter(s => s.isSpecial && ymdOf(s.date) === nextDateStr).map(s => s.label || s.tag).filter(Boolean);
        const poojaTitle = (poojaIt && poojaIt.title) || specialNames[0] || "";
        const usualStart = config.startTime || "";
        const startT = (poojaIt && (poojaIt.time || ((poojaIt.items || []).find(x => x.time) || {}).time)) || usualStart;
        const endT = poojaEnd(startT, config, poojaIt && poojaIt.endTime);
''', '''        const specialNames = allSlots.filter(s => s.isSpecial && ymdOf(s.date) === nextDateStr).map(s => s.label || s.tag).filter(Boolean);
        const usualStart = config.startTime || "";
        // Every published event that day, earliest first, plus special occasions with no event of their own
        const evStart = it => it.time || ((it.items || []).find(x => x.time) || {}).time || "";
        const dayEvents = poojaIt ? itineraries.filter(x => x.published && x.date === nextDateStr && !isClosure(x))
          .sort((a, b) => (pad5(evStart(a)) || "99").localeCompare(pad5(evStart(b)) || "99")) : [];
        const evTitles = dayEvents.map(x => (x.title || "").trim().toLowerCase());
        const events = dayEvents.map(x => { const st = evStart(x) || (dayEvents.length === 1 ? usualStart : ""), en = st ? poojaEnd(st, config, x.endTime) : "";
            return { title: x.title || "Pooja", st, en, time: st ? fmt12(st) + (en ? "–" + fmt12(en) : "") : "", items: (x.items || []).filter(y => y.name) }; })
          .concat(specialNames.filter(n => !evTitles.includes(n.trim().toLowerCase())).map(n => ({ title: n, time: "", items: [] })));
        const multiEvents = events.length > 1;
        const poojaTitle = multiEvents ? events.map(e => e.title).join(" · ") : (poojaIt && poojaIt.title) || specialNames[0] || "";
        const startT = (poojaIt && evStart(poojaIt)) || usualStart;
        const endT = multiEvents ? events.map(e => e.en || "").reduce((a, b) => (b > a ? b : a), poojaEnd(startT, config, poojaIt && poojaIt.endTime))
          : poojaEnd(startT, config, poojaIt && poojaIt.endTime);
''')

# WhatsApp text: one block per event
sub('''                  if (poojaItems.length) {
                    lines.push("");
                    lines.push("📋 Order of service");
                    poojaItems.forEach(function(x){ lines.push("• "+(x.time ? fmt12(x.time)+" " : "")+x.name); });
                  }
''', '''                  if (multiEvents) {
                    lines.push("");
                    lines.push("🗓 "+events.length+" events today");
                    events.forEach(function(ev, i){
                      lines.push("");
                      lines.push((i+1)+". *"+ev.title+"*"+(ev.time ? " — "+ev.time : ""));
                      ev.items.forEach(function(x){ lines.push("   • "+(x.time ? fmt12(x.time)+" " : "")+x.name); });
                    });
                  } else if (poojaItems.length) {
                    lines.push("");
                    lines.push("📋 Order of service");
                    poojaItems.forEach(function(x){ lines.push("• "+(x.time ? fmt12(x.time)+" " : "")+x.name); });
                  }
''')

# Card: a list of events in place of the single Order line
sub('''                {poojaItems.length > 0 && (
                  <div className="text-[11px] md:text-xs text-orange-800''', '''                {multiEvents && (
                  <div className="text-[11px] md:text-xs text-orange-900 bg-orange-50 border border-orange-200 rounded-md px-2 py-1 space-y-1">
                    <div className="font-bold">🗓 {events.length} events today</div>
                    {events.map((ev, i) => (
                      <div key={i}>
                        <div><b>{i + 1}. {ev.title}</b>{ev.time && <span className="text-orange-700"> · {ev.time}</span>}</div>
                        {ev.items.length > 0 && <div className="pl-3 text-orange-800">{ev.items.map(x => (x.time ? fmt12(x.time) + " " : "") + x.name).join(" · ")}</div>}
                      </div>))}
                  </div>)}
                {!multiEvents && poojaItems.length > 0 && (
                  <div className="text-[11px] md:text-xs text-orange-800''')
open(p, 'w').write(s)
