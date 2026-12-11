# Event items: a "To buy" list per event, appended to the day's "To buy for temple" (dashboard + WhatsApp)
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)

# events carry toBuy
sub('''note: (x.notes || "").trim() }); });''', '''note: (x.notes || "").trim(), toBuy: (x.toBuy || "").trim() }); });''')
# editor: keep toBuy on open/new/save
sub('''end: to24(x.end) || "", notes: x.notes || "" }; }));''', '''end: to24(x.end) || "", notes: x.notes || "", toBuy: x.toBuy || "" }; }));''')
sub('''setItems([{ name:"", time:"", end:"", notes:"" }]);''', '''setItems([{ name:"", time:"", end:"", notes:"", toBuy:"" }]);''')
sub('''notes:(x.notes||"").trim() }; })''', '''notes:(x.notes||"").trim(), toBuy:(x.toBuy||"").split(/[\\n,]+/).map(function(t){ return t.trim(); }).filter(Boolean).join(", ") }; })''')
sub('''setItems([...items, { name:"", time:last, end:"", notes:"" }]);''', '''setItems([...items, { name:"", time:last, end:"", notes:"", toBuy:"" }]);''')
sub('''  var setRow = function(idx, k, v) {''', '''  var [buyOpen, setBuyOpen] = useState({});
  var setRow = function(idx, k, v) {''')
sub('''<label className="text-[11px] font-semibold text-slate-500 col-span-2 sm:col-span-1">Note<input value={item.notes||""} onChange={function(e){ setRow(idx, "notes", e.target.value); }} placeholder="e.g. Bring flowers, in the main hall" className={ic + " w-full block"}/></label>
                    </div>''', '''<label className="text-[11px] font-semibold text-slate-500 col-span-2 sm:col-span-1">Note<input value={item.notes||""} onChange={function(e){ setRow(idx, "notes", e.target.value); }} placeholder="e.g. Bring flowers, in the main hall" className={ic + " w-full block"}/></label>
                    </div>
                    <div className="pl-8">
                      {buyOpen[idx] || item.toBuy
                        ? <label className="text-[11px] font-semibold text-rose-700 block">🛒 To buy for this event <span className="font-normal text-slate-400">(comma between items — added to “To buy for temple”)</span>
                            <input value={item.toBuy||""} onChange={function(e){ setRow(idx, "toBuy", e.target.value); }} autoFocus={!!buyOpen[idx] && !item.toBuy} placeholder="e.g. Coconuts 10, Milk 2 litres, Rose garland" className={ic + " w-full block border-rose-200"}/></label>
                        : <button onClick={function(){ var o = { ...buyOpen }; o[idx] = true; setBuyOpen(o); }} className="text-xs bg-rose-50 border border-rose-200 text-rose-700 px-2.5 py-1 rounded-lg font-semibold">🛒 To buy</button>}
                    </div>''')

# dashboard: append the events' items to "To buy for temple" (no repeats)
sub('''        const toBuy = (((lastSheet || {}).toBuy) || "").split(/\\n+/).map(x => x.trim()).filter(Boolean).join(", ") || "None";''',
'''        const buyList = (((lastSheet || {}).toBuy) || "").split(/\\n+/).map(x => x.trim()).filter(Boolean);
        events.forEach(e => (e.toBuy || "").split(/[\\n,]+/).map(x => x.trim()).filter(Boolean)
          .forEach(x => { if (!buyList.some(y => y.toLowerCase() === x.toLowerCase())) buyList.push(x); }));
        const toBuy = buyList.join(", ") || "None";''')
open(p, 'w').write(s)
