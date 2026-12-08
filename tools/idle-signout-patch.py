# Anyone signed in is signed out after 10 minutes without a tap, key press or scroll (not while a save is going out).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''const ADMIN_IDLE_MS = 2 * 60 * 1000;''', '''const ADMIN_IDLE_MS = 2 * 60 * 1000;
const SIGNOUT_IDLE_MS = 10 * 60 * 1000;   // everyone: signed out after 10 minutes without use''')
sub('''  // Bookings accepted or marked paid by Rota Leads reach Sponsorships and Donors through an admin's app''',
'''  const lastUse = useRef(Date.now());
  useEffect(() => {
    if (!userRole) return;
    lastUse.current = Date.now();
    const touch = () => { lastUse.current = Date.now(); };
    const evs = ["pointerdown", "keydown", "wheel", "touchstart", "scroll"];
    evs.forEach(e => window.addEventListener(e, touch, { passive: true, capture: true }));
    const check = () => { if (Date.now() - lastUse.current > SIGNOUT_IDLE_MS && !DB.pending) {
      try { sessionStorage.setItem("rota-idle-out", "1"); } catch (e) {}
      logout(); } };
    const iv = setInterval(check, 15000);
    const vis = () => { if (document.visibilityState === "visible") check(); };
    document.addEventListener("visibilitychange", vis);
    return () => { evs.forEach(e => window.removeEventListener(e, touch, { capture: true })); clearInterval(iv); document.removeEventListener("visibilitychange", vis); };
  }, [userRole]);
  // Bookings accepted or marked paid by Rota Leads reach Sponsorships and Donors through an admin's app''')
sub('''  var [siErr,   setSiErr]   = useState("");''', '''  var [siErr,   setSiErr]   = useState(function() {
    try { if (sessionStorage.getItem("rota-idle-out")) { sessionStorage.removeItem("rota-idle-out"); return "You were signed out after 10 minutes without use. Please sign in again."; } } catch (e) {}
    return ""; });''')
sub('''            <p className="text-slate-500 text-sm text-center mb-2">How would you like to sign in?</p>
''', '''            <p className="text-slate-500 text-sm text-center mb-2">How would you like to sign in?</p>
            {/10 minutes without use/.test(siErr) && <div className="text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2 text-center">🔒 {siErr}</div>}
''')
open(p, "w").write(s); print("ok")
