# Rota Sheet closing time: keep what the Rota Lead entered (now only if left empty);
# phone view gets Opening/Closing time boxes; admins can correct times on a closed sheet.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''      status:"closed", closingBalance:cb, closingTime:new Date().toTimeString().slice(0,5),''',
'''      status:"closed", closingBalance:cb, closingTime:s.closingTime || new Date().toTimeString().slice(0,5),''')
sub('''      closingTime:    new Date().toTimeString().slice(0,5),''',
'''      closingTime:    s.closingTime || new Date().toTimeString().slice(0,5),''')
sub('''      {/* Close button */}
      {!isClosed && (
        <button onClick={closeSheet}''',
'''      {/* Temple times — entered by the Rota Lead */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4">
        <div className="font-bold text-slate-800 mb-2">🕐 Temple times</div>
        <div className="grid grid-cols-2 gap-3">
          <label className="text-xs font-semibold text-slate-500">Opened at
            <input type="time" value={s.openingTime||""} onChange={function(e){up({openingTime:e.target.value});}} disabled={isClosed}
              className="mt-1 w-full border border-slate-200 rounded-xl px-3 py-2.5 text-base bg-white disabled:bg-slate-100"/></label>
          <label className="text-xs font-semibold text-slate-500">Closed at
            <input type="time" value={s.closingTime||""} onChange={function(e){up({closingTime:e.target.value});}} disabled={isClosed}
              className="mt-1 w-full border border-slate-200 rounded-xl px-3 py-2.5 text-base bg-white disabled:bg-slate-100"/></label>
        </div>
        {!isClosed && !s.closingTime && <p className="text-xs text-amber-700 mt-2">Enter the time the temple closed before closing the sheet — otherwise the time you close the sheet is used.</p>}
      </div>

      {/* Close button */}
      {!isClosed && (
        <button onClick={closeSheet}''')
sub('''          <div className="text-sm text-emerald-600">Closing Balance: £{s.closingBalance}</div>
        </div>
      )}
    </div>
  );''',
'''          <div className="text-sm text-emerald-600">Closing Balance: £{s.closingBalance}</div>
          {s.closingTime && <div className="text-xs text-emerald-700 mt-0.5">Temple closed at {s.closingTime}</div>}
        </div>
      )}
    </div>
  );''')
sub('''              <input type="time" value={s.openingTime||""} onChange={e=>up({openingTime:e.target.value})} disabled={isClosed}''',
'''              <input type="time" value={s.openingTime||""} onChange={e=>up({openingTime:e.target.value})} disabled={isClosed && !isAdmin} title={isClosed && isAdmin ? "Admins can correct this on a closed sheet" : ""}''')
sub('''              <input type="time" value={s.closingTime||""} onChange={e=>up({closingTime:e.target.value})} disabled={isClosed}''',
'''              <input type="time" value={s.closingTime||""} onChange={e=>up({closingTime:e.target.value})} disabled={isClosed && !isAdmin} title={isClosed && isAdmin ? "Admins can correct this on a closed sheet" : ""}''')
open(p, "w").write(s)
print("ok")
