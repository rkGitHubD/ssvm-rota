# Event Schedule editor: checks cover every event on that date (other entries too); point to an existing entry for the date
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)

sub('''  var closeT = templeClose(config);
  var [askEarly, setAskEarly] = useState(false);''', '''  var closeT = templeClose(config);
  var [askEarly, setAskEarly] = useState(false);
  // Other event entries on the same date, and the check of all that day's events together
  var sameDay = function(id, date) { return date ? (itineraries||[]).filter(function(x){ return x.id !== id && x.date === date && !isClosure(x); }) : []; };
  var otherRows = function(id, date) { return dayEventList(sameDay(id, date), config).filter(function(e){ return e.st; }).map(function(e){ return { name:e.title, time:e.st, end:e.en || e.st }; }); };
  var dayCheck = function(rows, id, date) { var mine = rows.map(function(x){ return { name:x.name||"", time:x.time||"", end:x.end||"" }; });
    var own = checkDayEvents(mine, closeT), all = checkDayEvents(mine.concat(otherRows(id, date)), closeT);
    return { ...own, errs: own.errs.length ? own.errs : all.errs, last: all.last || own.last, early: all.early, late: all.late, gaps: all.gaps, dayFirst: all.first || own.first, ownLast: own.last }; };''')
sub('''    var chk = checkDayEvents(rows.map(function(x){ return { name:x.name||"", time:x.time||"", end:x.end||"" }; }), closeT);
    if (!closure && formDate) {''', '''    var chk = dayCheck(rows, formId, formDate);
    if (!closure && formDate) {''')
sub('''    var dayStart = !closure && formDate ? chk.first : formTime, dayEnd = !closure && formDate ? chk.last : formEnd;''',
    '''    var dayStart = !closure && formDate ? chk.first : formTime, dayEnd = !closure && formDate ? chk.ownLast : formEnd;''')
sub('''          var chk = checkDayEvents(items.map(function(x){ return { name:x.name||"", time:x.time||"", end:x.end||"" }; }), closeT);
          var ic =''', '''          var chk = dayCheck(items, formId, formDate), others = sameDay(formId, formDate);
          var ic =''')
sub('''{askEarly && (function(){ var chk = checkDayEvents(items.map(function(x){ return { name:x.name||"", time:x.time||"", end:x.end||"" }; }), closeT); return (''',
    '''{askEarly && (function(){ var chk = dayCheck(items, formId, formDate); return (''')
sub('''{dated ? "🎉 Events on this day (" + chk.count + ")" : "Order of Service (" + chk.count + " items)"}</div>''',
    '''{dated ? "🎉 Events on this day (" + chk.count + ")" : "Order of Service (" + chk.count + " items)"}</div>
              {dated && others.length > 0 && <div className="mt-2 text-xs bg-amber-50 border border-amber-200 text-amber-900 rounded-lg px-2 py-1.5">
                Also on this date: {others.map(function(o){ return <span key={o.id}><b>{o.title}</b>{o.time ? " (" + fmt12(to24(o.time) || o.time) + (o.endTime ? "–" + fmt12(o.endTime) : "") + ")" : ""}{o.published ? "" : " · draft"} <button onClick={function(){ openEdit(o); }} className="underline text-indigo-700 mr-2">open</button></span>; })}
                — it's clearer to keep all of a day's events in one entry. They're checked together for overlaps and the closing time.</div>}''')
sub('''{!chk.errs.length && chk.first && <div className="text-slate-600">🕐 Day runs <b>{fmt12(chk.first)}–{fmt12(chk.last)}</b>''',
    '''{!chk.errs.length && chk.first && <div className="text-slate-600">🕐 Day runs <b>{fmt12(chk.dayFirst)}–{fmt12(chk.last)}</b>''')
open(p, 'w').write(s)
