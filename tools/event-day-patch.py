# Event Schedule: a day holds one or more events, each with start/end time pickers and a note;
# timings checked up to closing time. Dashboard: timings 2nd line, then "Special events" (Regular pooja not counted).
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)

# ── shared helpers ──
sub('const REGULAR_POOJA = "Regular pooja";\n', '''const REGULAR_POOJA = "Regular pooja";
// "10:00 AM", "6.30pm", "18:30" → "HH:MM" (24h); "" if not a time
const to24 = t => { const m = /^\\s*(\\d{1,2})(?:[:.](\\d{2}))?\\s*(am|pm|a\\.m\\.|p\\.m\\.)?/i.exec(t || ""); if (!m) return "";
  let h = +m[1]; const mi = m[2] || "00", ap = (m[3] || "").toLowerCase()[0];
  if (!m[2] && !ap) return ""; if (ap === "p" && h < 12) h += 12; if (ap === "a" && h === 12) h = 0;
  return h > 23 || +mi > 59 ? "" : String(h).padStart(2, "0") + ":" + mi; };
// The events of one day from its published event records: each order-of-service row with a time is an event
// (start, end, note); a record without timed rows is one event. Sorted by start.
const dayEventList = (recs, config) => {
  const out = [];
  (recs || []).forEach(rec => {
    const rows = (rec.items || []).filter(x => x.name && to24(x.time));
    if (rows.length) rows.forEach((x, i) => { const st = to24(x.time), nx = rows[i + 1] ? to24(rows[i + 1].time) : "";
        out.push({ title: x.name, st, en: to24(x.end) || (nx > st ? nx : "") || pad5(rec.endTime) || poojaEnd(st, config), note: (x.notes || "").trim() }); });
    else { const st = to24(rec.time); out.push({ title: rec.title || "Event", st, en: st ? poojaEnd(st, config, rec.endTime) : "", note: (rec.description || "").trim() }); }
  });
  return out.sort((a, b) => (a.st || "99").localeCompare(b.st || "99"))
    .map(e => ({ ...e, time: e.st ? fmt12(e.st) + (e.en ? "–" + fmt12(e.en) : "") : "" }));
};
// Checks a day's events: problems that stop saving, and whether they finish before the temple closes
const checkDayEvents = (rows, closeT) => {
  const errs = [], ev = rows.filter(x => x.name.trim() || x.time || x.end);
  ev.forEach((x, i) => { const n = x.name.trim() || "Event " + (i + 1);
    if (!x.name.trim()) errs.push("Event " + (i + 1) + " needs a name");
    if (!x.time || !x.end) errs.push(n + ": enter both the start and the end time");
    else if (x.end <= x.time) errs.push(n + ": the end time must be after the start time"); });
  const timed = ev.filter(x => x.time && x.end && x.end > x.time).slice().sort((a, b) => a.time.localeCompare(b.time));
  timed.forEach((x, i) => { const nx = timed[i + 1]; if (nx && nx.time < x.end) errs.push((x.name.trim() || "An event") + " (" + fmt12(x.time) + "–" + fmt12(x.end) + ") overlaps " + (nx.name.trim() || "the next event") + " (" + fmt12(nx.time) + ")"); });
  const last = timed.reduce((a, x) => (x.end > a ? x.end : a), "");
  const gaps = timed.map((x, i) => timed[i + 1] && timed[i + 1].time > x.end ? fmt12(x.end) + "–" + fmt12(timed[i + 1].time) : "").filter(Boolean);
  return { errs, count: ev.length, first: timed.length ? timed[0].time : "", last, early: !!(last && last < closeT), late: !!(last && last > closeT), gaps };
};
''')

# ── Event Schedule editor ──
sub('function MDItinerary({ itineraries, upItineraries, showToast, specials=[], upSpecials, rotas={} }) {',
    'function MDItinerary({ itineraries, upItineraries, showToast, specials=[], upSpecials, rotas={}, config={} }) {\n  var closeT = templeClose(config);\n  var [askEarly, setAskEarly] = useState(false);')
sub('<MDItinerary    itineraries={itineraries} upItineraries={upItineraries} showToast={showToast} specials={specials} upSpecials={upSpecials} rotas={rotas}/>',
    '<MDItinerary    itineraries={itineraries} upItineraries={upItineraries} showToast={showToast} specials={specials} upSpecials={upSpecials} rotas={rotas} config={config}/>')
# rows: name, time (start), end, notes — times as HH:MM
sub('''    setItems(itin.items||[]); setNiName(""); setNiTime(""); setNiNotes("");
    setEditId(itin.id);''', '''    setItems((itin.items||[]).map(function(x){ return { ...x, time: to24(x.time) || "", end: to24(x.end) || "", notes: x.notes || "" }; }));
    setNiName(""); setNiTime(""); setNiNotes(""); setAskEarly(false);
    setEditId(itin.id);''')
sub('''    setItems([]); setNiName(""); setNiTime(""); setNiNotes("");
    setEditId(id);''', '''    setItems([{ name:"", time:"", end:"", notes:"" }]); setNiName(""); setNiTime(""); setNiNotes(""); setAskEarly(false);
    setEditId(id);''')
sub('''  var save = function() {
    if (!formTitle.trim()) { showToast("Title is required","error"); return; }
    if (formTime && !formDate) { showToast("Choose the date for this pooja, or clear the time","error"); return; }
    var closure = formKind === "closure";
    if (!closure && formDate && (!formTime || !formEnd)) { showToast("Enter the start and end time for this pooja","error"); return; }
    if (!closure && formDate && formEnd <= formTime) { showToast("The end time must be after the start time","error"); return; }''',
'''  var save = function(force) {
    if (!formTitle.trim()) { showToast("Title is required","error"); return; }
    var closure = formKind === "closure";
    var rows = items.filter(function(x){ return (x.name||"").trim() || x.time || x.end; });
    var chk = checkDayEvents(rows.map(function(x){ return { name:x.name||"", time:x.time||"", end:x.end||"" }; }), closeT);
    if (!closure && formDate) {
      if (!chk.count) { showToast("Add at least one event with its start and end time","error"); return; }
      if (chk.errs.length) { showToast(chk.errs[0],"error"); return; }
      if (chk.early && force !== true) { setAskEarly(true); return; }
    }
    setAskEarly(false);
    // A dated day runs from its first event's start to its last event's end
    var dayStart = !closure && formDate ? chk.first : formTime, dayEnd = !closure && formDate ? chk.last : formEnd;
    var cleanItems = rows.map(function(x){ return { name:(x.name||"").trim(), time:x.time||"", end:x.end||"", notes:(x.notes||"").trim() }; })
      .sort(function(a, b){ return (a.time||"99").localeCompare(b.time||"99"); });''')
sub('''    var updated = { id:formId, title:formTitle.trim(), description:formDesc, items: closure ? [] : items, published:formPub, date:formDate, time: closure ? "" : formTime, endTime: closure || !formDate ? "" : formEnd, specialKey:specialKey, kind: closure ? "closure" : "" };''',
'''    var updated = { id:formId, title:formTitle.trim(), description:formDesc, items: closure ? [] : cleanItems, published:formPub, date:formDate, time: closure ? "" : dayStart, endTime: closure || !formDate ? "" : dayEnd, specialKey:specialKey, kind: closure ? "closure" : "" };''')
sub('''    showToast((formPub ? "Saved & published" : "Saved as draft") + note + (clash && !closure && !isClosure(clash) ? " — note: \\"" + clash.title + "\\" is also set for this date" : ""));''',
'''    showToast((formPub ? "Saved & published" : "Saved as draft") + note + (clash && !closure && !isClosure(clash) ? " — note: \\"" + clash.title + "\\" is also set for this date" : "")
      + (!closure && formDate && chk.early ? " · Regular pooja " + fmt12(chk.last) + "–" + fmt12(closeT) : ""));''')
sub('''  var addItem = function() {
    if (!niName.trim()) return;
    setItems([...items, { name:niName.trim(), time:niTime, notes:niNotes }]);
    setNiName(""); setNiTime(""); setNiNotes("");
  };''', '''  var addItem = function() {
    var last = items.reduce(function(a, x){ return x.end && x.end > a ? x.end : a; }, "");
    setItems([...items, { name:"", time:last, end:"", notes:"" }]); setAskEarly(false);
  };
  var setRow = function(idx, k, v) { setItems(items.map(function(x, i){ return i === idx ? { ...x, [k]: v } : x; })); setAskEarly(false); };''')

# Day header: dated days get no own start/end inputs (worked out from the events)
sub('''            <div className={formKind==="closure" ? "invisible" : ""}>
              <label className="text-xs font-semibold text-slate-500 block mb-1">Start time{formDate ? " *" : ""}</label>''',
'''            <div className={formKind==="closure" || formDate ? "hidden" : ""}>
              <label className="text-xs font-semibold text-slate-500 block mb-1">Start time</label>''')
sub('''            <div className={formKind==="closure" || !formDate ? "hidden" : ""}>
              <label className="text-xs font-semibold text-slate-500 block mb-1">End time *</label>''',
'''            <div className="hidden">
              <label className="text-xs font-semibold text-slate-500 block mb-1">End time</label>''')
sub('''placeholder={formKind==="closure" ? "e.g. Temple closed — Christmas Day" : "e.g. Sunday Pooja — Order of Service"}''',
    '''placeholder={formKind==="closure" ? "e.g. Temple closed — Christmas Day" : formDate ? "e.g. Vaikunta Ekadasi" : "e.g. Sunday Pooja — Order of Service"}''')
sub('''<label className="text-xs font-semibold text-slate-500 block mb-1">Title *</label>''',
    '''<label className="text-xs font-semibold text-slate-500 block mb-1">{formKind!=="closure" && formDate ? "Day title (the occasion) *" : "Title *"}</label>''')

# Events section replaces the Order of Service list + add box
a = s.index('''        {formKind !== "closure" && <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="px-5 py-3 border-b border-slate-100 bg-slate-50 font-semibold text-slate-700 text-sm">Order of Service ({items.length} items)</div>''')
b = s.index('''        <div className="flex gap-3">
          <button onClick={save} className="flex-1 bg-emerald-600 text-white rounded-xl py-3 text-sm font-bold hover:bg-emerald-700">Save Event''', a)
s = s[:a] + '''        {formKind !== "closure" && (function(){
          var dated = !!formDate;
          var chk = checkDayEvents(items.map(function(x){ return { name:x.name||"", time:x.time||"", end:x.end||"" }; }), closeT);
          var ic = "border border-slate-200 rounded-lg px-2 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white";
          return (
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
            <div className="px-5 py-3 border-b border-slate-100 bg-slate-50">
              <div className="font-semibold text-slate-700 text-sm">{dated ? "🎉 Events on this day (" + chk.count + ")" : "Order of Service (" + chk.count + " items)"}</div>
              <div className="text-xs text-slate-500 mt-0.5">{dated
                ? "A day can have one or more events. Give each one a start and end time, and a note if needed. The temple closes at " + fmt12(closeT) + " — if the events finish earlier, \\u201c" + REGULAR_POOJA + "\\u201d fills the rest of the day."
                : "Times are optional for the regular pooja."}</div>
            </div>
            <div className="divide-y divide-slate-100">
              {items.map(function(item, idx) {
                var bad = dated && (item.name || item.time || item.end) && (!item.time || !item.end || item.end <= item.time);
                return (
                  <div key={idx} className={"px-4 py-3 space-y-2 " + (bad ? "bg-red-50" : "")}>
                    <div className="flex items-center gap-2">
                      <div className="flex-shrink-0 w-6 h-6 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xs font-bold">{idx+1}</div>
                      <input value={item.name||""} onChange={function(e){ setRow(idx, "name", e.target.value); }} placeholder={dated ? "Event name e.g. Ganesha Abhishekam *" : "Item e.g. Ganapathi Pooja"} className={ic + " flex-1 min-w-0"}/>
                      <button onClick={function(){removeItem(idx);}} title="Remove" className="w-7 h-7 rounded bg-red-50 hover:bg-red-100 text-red-500 text-xs flex items-center justify-center flex-shrink-0">✕</button>
                    </div>
                    <div className="grid grid-cols-2 sm:grid-cols-[8rem,8rem,1fr] gap-2 pl-8">
                      <label className="text-[11px] font-semibold text-slate-500">Start{dated ? " *" : ""}<input type="time" value={item.time||""} onChange={function(e){ setRow(idx, "time", e.target.value); }} className={ic + " w-full block"}/></label>
                      <label className="text-[11px] font-semibold text-slate-500">End{dated ? " *" : ""}<input type="time" value={item.end||""} onChange={function(e){ setRow(idx, "end", e.target.value); }} className={ic + " w-full block"}/></label>
                      <label className="text-[11px] font-semibold text-slate-500 col-span-2 sm:col-span-1">Note<input value={item.notes||""} onChange={function(e){ setRow(idx, "notes", e.target.value); }} placeholder="e.g. Bring flowers, in the main hall" className={ic + " w-full block"}/></label>
                    </div>
                  </div>);
              })}
            </div>
            <div className="px-4 py-3 border-t border-slate-100 bg-slate-50 space-y-2">
              <button onClick={addItem} className="w-full bg-indigo-600 text-white rounded-lg py-2 text-sm font-bold hover:bg-indigo-700">+ Add {dated ? "another event" : "an item"}</button>
              {dated && chk.count > 0 && (
                <div className="text-xs space-y-1">
                  {chk.errs.map(function(e, i){ return <div key={i} className="text-red-600 font-semibold">⚠ {e}</div>; })}
                  {!chk.errs.length && chk.first && <div className="text-slate-600">🕐 Day runs <b>{fmt12(chk.first)}–{fmt12(chk.last)}</b>
                    {chk.early && <span className="text-amber-700"> · {REGULAR_POOJA} {fmt12(chk.last)}–{fmt12(closeT)}</span>}
                    {chk.late && <span className="text-indigo-700"> · goes beyond the usual closing time ({fmt12(closeT)})</span>}</div>}
                  {!chk.errs.length && chk.gaps.length > 0 && <div className="text-amber-700">Gap between events: {chk.gaps.join(", ")}</div>}
                </div>)}
            </div>
          </div>); })()}

        {askEarly && (function(){ var chk = checkDayEvents(items.map(function(x){ return { name:x.name||"", time:x.time||"", end:x.end||"" }; }), closeT); return (
          <div className="bg-amber-50 border border-amber-300 rounded-2xl p-4 space-y-3">
            <div className="text-sm text-amber-900"><b>The events finish at {fmt12(chk.last)}, but the temple closes at {fmt12(closeT)}.</b> Is that right?
              If you save as it is, the schedule and WhatsApp message show <b>{REGULAR_POOJA} {fmt12(chk.last)}–{fmt12(closeT)}</b>.</div>
            <div className="flex gap-2 flex-wrap">
              <button onClick={function(){ addItem(); }} className="text-sm bg-white border border-amber-300 text-amber-800 px-3 py-2 rounded-lg font-semibold">+ Add another event</button>
              <button onClick={function(){ save(true); }} className="text-sm bg-amber-600 text-white px-3 py-2 rounded-lg font-bold">Save — {REGULAR_POOJA} until {fmt12(closeT)}</button>
            </div>
          </div>); })()}

''' + s[b:]
sub('''<button onClick={save} className="flex-1 bg-emerald-600 text-white rounded-xl py-3 text-sm font-bold hover:bg-emerald-700">Save Event</button>''', '''<button onClick={function(){ save(false); }} className="flex-1 bg-emerald-600 text-white rounded-xl py-3 text-sm font-bold hover:bg-emerald-700">Save Event</button>''')
# List view: count events
sub('''{!isClosure(itin) && <p className="text-xs text-slate-400 mt-1">{(itin.items||[]).length} items</p>}''',
    '''{!isClosure(itin) && <p className="text-xs text-slate-400 mt-1">{itin.date ? (itin.items||[]).length + ((itin.items||[]).length === 1 ? " event" : " events") + ((itin.items||[]).length ? ": " + (itin.items||[]).map(function(x){ return x.name; }).join(" · ") : "") : (itin.items||[]).length + " items"}</p>}''')

# ── Dashboard ──
sub('''        const evTitles = dayEvents.map(x => (x.title || "").trim().toLowerCase());
        const events = dayEvents.map(x => { const st = evStart(x) || (dayEvents.length === 1 ? usualStart : ""), en = st ? poojaEnd(st, config, x.endTime) : "";
            return { title: x.title || "Pooja", st, en, time: st ? fmt12(st) + (en ? "–" + fmt12(en) : "") : "", items: (x.items || []).filter(y => y.name) }; })
          .concat(specialNames.filter(n => !evTitles.includes(n.trim().toLowerCase())).map(n => ({ title: n, time: "", items: [] })));
        // Events finishing before the temple closes: Regular pooja until closing time
        const evLast = events.map(e => e.en || "").reduce((a, b) => (b > a ? b : a), "");
        const closeT = templeClose(config);
        if (dayEvents.length && evLast && evLast < closeT)
          events.push({ title: REGULAR_POOJA, st: evLast, en: closeT, time: fmt12(evLast) + "–" + fmt12(closeT), items: [], auto: true });
        const multiEvents = events.length > 1;
        const poojaTitle = multiEvents ? events.filter(e => !e.auto).map(e => e.title).join(" · ") : (poojaIt && poojaIt.title) || specialNames[0] || "";
        const startT = (poojaIt && evStart(poojaIt)) || usualStart;
        const endT = multiEvents ? events.map(e => e.en || "").reduce((a, b) => (b > a ? b : a), poojaEnd(startT, config, poojaIt && poojaIt.endTime))
          : poojaEnd(startT, config, poojaIt && poojaIt.endTime);
        const timeText = startT ? fmt12(startT) + (endT ? "–" + fmt12(endT) : "") : "";
        const timeChanged = !!(startT && usualStart && fmt12(startT) !== fmt12(usualStart));''',
'''        // The day's special events (every published event record, each timed row an event), earliest first
        const events = dayEventList(dayEvents, config);
        const evFirst = events.map(e => e.st || "").filter(Boolean).reduce((a, b) => (!a || b < a ? b : a), "");
        const evLast = events.map(e => e.en || "").reduce((a, b) => (b > a ? b : a), "");
        // Events finishing before the temple closes: Regular pooja until closing time (not counted as an event)
        const closeT = templeClose(config);
        const regular = dayEvents.length && evLast && evLast < closeT ? { title: REGULAR_POOJA, time: fmt12(evLast) + "–" + fmt12(closeT) } : null;
        const multiEvents = events.length > 0;
        const poojaTitle = dayEvents.length ? dayEvents.map(x => x.title).filter(Boolean).join(" · ") : specialNames[0] || "";
        // Timings: first event's start to last event's end; changed if either differs from the usual
        const usualEnd = poojaEnd(usualStart, config);
        const startT = evFirst || usualStart;
        const endT = evFirst ? evLast : usualEnd;
        const timeText = startT ? fmt12(startT) + (endT ? "–" + fmt12(endT) : "") : "";
        const usualText = usualStart ? fmt12(usualStart) + (usualEnd ? "–" + fmt12(usualEnd) : "") : "";
        const timeChanged = !!(startT && usualStart && timeText !== usualText);''')
# WhatsApp: date, timings, Special events
sub('''                  lines.push("📅 *"+dateLong+"*");
                  if (poojaTitle) lines.push("🕉 "+poojaTitle);
                  if (closedOn(itineraries, nextDateStr)) lines.push("🚫 Temple closed"+(dayIt.title ? " — "+dayIt.title : ""));
                  else if (timeChanged) lines.push("⏰ NEW TIME: "+timeText+" (usually "+fmt12(usualStart)+") · "+config.location);
                  else lines.push("🕐 "+timeText+" · "+config.location);
                  if (multiEvents) {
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
                  }''',
'''                  lines.push("📅 *"+dateLong+"*");
                  if (closedOn(itineraries, nextDateStr)) lines.push("🚫 Temple closed"+(dayIt.title ? " — "+dayIt.title : ""));
                  else if (timeChanged) lines.push("⏰ NEW TIME: "+timeText+" (usually "+usualText+") · "+config.location);
                  else lines.push("🕐 "+timeText+" · "+config.location);
                  if (multiEvents) {
                    lines.push("🎉 *Special events"+(poojaTitle ? " — "+poojaTitle : "")+"* ("+events.length+")");
                    events.forEach(function(ev){ lines.push("• "+(ev.time ? ev.time+" " : "")+ev.title+(ev.note ? " — "+ev.note : "")); });
                    if (regular) lines.push("🕉 "+regular.title+" "+regular.time);
                  } else if (poojaTitle) lines.push("🕉 "+poojaTitle);''')
# Card: time row usual text; Special events box
sub('''<span className="font-normal">(usually {fmt12(usualStart)})</span>''', '''<span className="font-normal">(usually {usualText})</span>''')
a = s.index('''                {multiEvents && (
                  <div className="text-[11px] md:text-xs text-orange-900''')
b = s.index('''                {!multiEvents && poojaItems.length > 0 && (''', a)
s = s[:a] + '''                {multiEvents && (
                  <div className="text-[11px] md:text-xs text-orange-900 bg-orange-50 border border-orange-200 rounded-md px-2 py-1 space-y-0.5">
                    <div className="font-bold">🎉 Special events ({events.length})</div>
                    {events.map((ev, i) => (
                      <div key={i}>• {ev.time && <span className="text-orange-700 font-semibold">{ev.time} </span>}<b>{ev.title}</b>{ev.note && <span className="text-orange-700"> — {ev.note}</span>}</div>))}
                    {regular && <div className="text-slate-600 pt-0.5 border-t border-orange-200">🕉 {regular.title} · {regular.time}</div>}
                  </div>)}
''' + s[b:]

# ── Temple Schedule card rows: start–end ──
sub('''                  {item.time ? <span className="mr-3">{item.time}</span> : null}
                  {item.notes ? <span>{item.notes}</span> : null}
                </div>
              </div>
            </div>
          ))}
        </div>
      </>}''', '''                  {item.time ? <span className="mr-3">{to24(item.time) ? fmt12(to24(item.time)) + (to24(item.end) ? "–" + fmt12(to24(item.end)) : "") : item.time}</span> : null}
                  {item.notes ? <span>{item.notes}</span> : null}
                </div>
              </div>
            </div>
          ))}
        </div>
      </>}''')
open(p, 'w').write(s)
