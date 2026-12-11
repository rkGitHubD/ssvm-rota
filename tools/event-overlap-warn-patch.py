# Event Schedule: overlapping events are shown as a warning, not a stop
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)
sub('''  timed.forEach((x, i) => { const nx = timed[i + 1]; if (nx && nx.time < x.end) errs.push(''',
    '''  const overlaps = [];
  timed.forEach((x, i) => { const nx = timed[i + 1]; if (nx && nx.time < x.end) overlaps.push(''')
sub('''  return { errs, count: ev.length,''', '''  return { errs, overlaps, count: ev.length,''')
sub('''return { ...own, errs: own.errs.length ? own.errs : all.errs, last:''', '''return { ...own, errs: own.errs, overlaps: all.overlaps, last:''')
sub('''                  {!chk.errs.length && chk.gaps.length > 0 && <div className="text-amber-700">Gap between events: {chk.gaps.join(", ")}</div>}''',
    '''                  {!chk.errs.length && chk.overlaps.map(function(o, i){ return <div key={"o" + i} className="text-amber-700 font-semibold">⚠ Overlap: {o} — you can still save</div>; })}
                  {!chk.errs.length && chk.gaps.length > 0 && <div className="text-amber-700">Gap between events: {chk.gaps.join(", ")}</div>}''')
# tell them on save too
sub('''      + (!closure && formDate && chk.early ? " · finishes by " + fmt12(closeT) : ""));''',
    '''      + (!closure && formDate && chk.early ? " · finishes by " + fmt12(closeT) : "")
      + (!closure && formDate && chk.overlaps.length ? " · note: " + chk.overlaps.length + (chk.overlaps.length === 1 ? " overlap" : " overlaps") + " in the timings" : ""));''')
open(p, 'w').write(s)
