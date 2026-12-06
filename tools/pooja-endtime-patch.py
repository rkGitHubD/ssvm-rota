# Dated (special) poojas: Start time and End time both required; the end time is used
# everywhere (dashboard card, WhatsApp, invitation, schedule). Regular pooja: usual time.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''  var [formTime,   setFormTime]   = useState("");''', '''  var [formTime,   setFormTime]   = useState("");
  var [formEnd,    setFormEnd]    = useState("");''')
sub('''setFormDate(""); setFormTime(""); setFormKind("");''', '''setFormDate(""); setFormTime(""); setFormEnd(""); setFormKind("");''')
sub('''setFormTime(itin.time||""); setFormKind(itin.kind||"");''', '''setFormTime(itin.time||""); setFormEnd(itin.endTime||""); setFormKind(itin.kind||"");''')
sub('''    var closure = formKind === "closure";
    if (closure && !formDate)''', '''    var closure = formKind === "closure";
    if (!closure && formDate && (!formTime || !formEnd)) { showToast("Enter the start and end time for this pooja","error"); return; }
    if (!closure && formDate && formEnd <= formTime) { showToast("The end time must be after the start time","error"); return; }
    if (closure && !formDate)''')
sub('''time: closure ? "" : formTime, specialKey''', '''time: closure ? "" : formTime, endTime: closure || !formDate ? "" : formEnd, specialKey''')
sub('''          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs font-semibold text-slate-500 block mb-1">{formKind==="closure" ? "Rota day closed *" : "Date (for a one-off event)"}</label>''',
'''          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            <div className="col-span-2 sm:col-span-1">
              <label className="text-xs font-semibold text-slate-500 block mb-1">{formKind==="closure" ? "Rota day closed *" : "Date (for a one-off event)"}</label>''')
sub('''              <label className="text-xs font-semibold text-slate-500 block mb-1">Start time</label>
              <input type="time" value={formTime} onChange={function(e){setFormTime(e.target.value);}}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"/>
            </div>''',
'''              <label className="text-xs font-semibold text-slate-500 block mb-1">Start time{formDate ? " *" : ""}</label>
              <input type="time" value={formTime} onChange={function(e){setFormTime(e.target.value);}}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"/>
            </div>
            <div className={formKind==="closure" || !formDate ? "hidden" : ""}>
              <label className="text-xs font-semibold text-slate-500 block mb-1">End time *</label>
              <input type="time" value={formEnd} onChange={function(e){setFormEnd(e.target.value);}}
                className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"/>
            </div>''')
sub('''{formDate && <button onClick={function(){ setFormDate(""); setFormTime(""); }}''', '''{formDate && <button onClick={function(){ setFormDate(""); setFormTime(""); setFormEnd(""); }}''')
# use the end time
sub('''const poojaEnd = (start, config) => {''', '''const poojaEnd = (start, config, end) => { if (pad5(end)) return pad5(end);''')
sub('''  const start = (it && it.time) || "", end = start ? poojaEnd(start, config) : "";''',
'''  const start = (it && it.time) || "", end = start ? poojaEnd(start, config, it && it.endTime) : "";''')
sub('''        const endT = poojaEnd(startT, config);''', '''        const endT = poojaEnd(startT, config, poojaIt && poojaIt.endTime);''')
sub('''(it.time ? " · " + it.time : "")
  : "";''', '''(it.time ? " · " + fmt12(it.time) + (it.endTime ? "–" + fmt12(it.endTime) : "") : "")
  : "";''')
open(p, "w").write(s)
print("ok")
