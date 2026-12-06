# Phone Rota Sheet: Reopen a closed sheet (admins any time; Rota Leads on the sheet's own day).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''          {s.closingTime && <div className="text-xs text-emerald-700 mt-0.5">Temple closed at {s.closingTime}</div>}
        </div>
      )}''', '''          {s.closingTime && <div className="text-xs text-emerald-700 mt-0.5">Temple closed at {s.closingTime}</div>}
          {(isAdmin || localDay(new Date()) === String(s.date || "").slice(0, 10)) && (
            <button onClick={function(){ up({ status: "open" }); showToast("Sheet reopened — close it again when done"); }}
              className="mt-3 w-full bg-amber-500 hover:bg-amber-600 text-white rounded-xl py-3 font-bold text-base active:scale-95 transition-transform">↩ Reopen Sheet</button>)}
        </div>
      )}''')
open(p, "w").write(s)
print("ok")
