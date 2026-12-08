# Admin lock: an admin chooses "Rota only" or "Admin" at sign-in. Rota only = the app as a Rota Lead sees it.
# Opening Admin again needs the PIN (checked by the server); 🔒 locks it; 2 minutes without use locks it.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)

sub('''function ChangePinDialog({''', '''// ── Admin lock (Rota only mode) ──
const ADMIN_IDLE_MS = 2 * 60 * 1000;
function AdminModeChooser({ name, onPick }) {
  const opt = (k, icon, t, d, cls) => <button onClick={() => onPick(k)} className={"w-full text-left rounded-xl border-2 p-3 flex gap-3 items-start " + cls}>
    <span className="text-2xl leading-none">{icon}</span><span className="min-w-0"><span className="block font-bold text-sm">{t}</span><span className="block text-xs text-slate-500 mt-0.5">{d}</span></span></button>;
  return (
    <div className="fixed inset-0 z-[60] bg-black/50 flex items-start sm:items-center justify-center px-3 pt-16 sm:p-3">
      <div className="bg-white text-slate-800 rounded-2xl shadow-2xl w-full max-w-sm p-4 space-y-3">
        <div><h3 className="font-bold text-base">🙏 Namaste {String(name || "").split(" ")[0]}</h3><p className="text-xs text-slate-500">What are you doing now?</p></div>
        {opt("rota", "📋", "Rota only", "Rota Calendar, Rota Report, Requests and Pooja Bookings. Admin and Finance stay locked.", "border-indigo-200 hover:border-indigo-400 bg-indigo-50/40")}
        {opt("admin", "🔐", "Admin", "Everything, including Finance. Locks itself after 2 minutes without use.", "border-slate-200 hover:border-slate-400")}
      </div>
    </div>);
}
function AdminUnlockDialog({ user, members = [], onClose, onOk }) {
  const [pin, setPin] = useState(""), [err, setErr] = useState(""), [busy, setBusy] = useState(false);
  const go = async () => {
    if (!pin) return setErr("Enter your PIN");
    setBusy(true); setErr("");
    try {
      if (isConfigured()) {
        const res = await DB.rpc("rota_login", { p_ident: user.email || user.name, p_pin: pin });
        if (res && res.token) DB.rpc("rota_logout", { p_token: res.token }).catch(() => {});
        if (!res || res.error || !res.member || res.member.id !== user.memberId || !res.member.isAdmin) { setBusy(false); return setErr((res && res.error) || "That PIN isn't right"); }
      } else { const m = members.find(x => x.id === user.memberId); if (!m || m.pin !== pin) { setBusy(false); return setErr("That PIN isn't right"); } }
      onOk();
    } catch (e) { setBusy(false); setErr("Couldn't reach the server — check the connection"); }
  };
  return (
    <div className="fixed inset-0 z-[60] bg-black/40 flex items-start sm:items-center justify-center px-3 pt-16 sm:p-3" onClick={onClose}>
      <div className="bg-white text-slate-800 rounded-2xl shadow-2xl w-full max-w-xs p-4 space-y-2.5" onClick={e => e.stopPropagation()}>
        <div className="flex items-start gap-3"><div className="flex-1 min-w-0"><h3 className="font-bold text-base">🔐 Open Admin</h3><p className="text-xs text-slate-500 truncate">{user.name} · enter your PIN</p></div>
          <button onClick={onClose} aria-label="Close" className="w-8 h-8 rounded-full hover:bg-slate-100 text-slate-400 text-lg leading-none">×</button></div>
        <input type="password" inputMode="numeric" autoComplete="current-password" autoFocus value={pin} onChange={e => setPin(e.target.value.replace(/\\D/g, "").slice(0, 8))}
          onKeyDown={e => { if (e.key === "Enter") go(); }} className="w-full border border-slate-200 rounded-lg px-2 py-2 text-base tracking-widest text-center focus:outline-none focus:ring-2 focus:ring-indigo-300"/>
        {err && <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
        <div className="flex gap-2"><button onClick={onClose} className="flex-1 bg-slate-100 text-slate-600 rounded-lg py-2 text-sm font-semibold">Cancel</button>
          <button onClick={go} disabled={busy} className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg py-2 text-sm font-bold disabled:opacity-60">{busy ? "Checking…" : "Open Admin"}</button></div>
        <p className="text-[11px] text-slate-400 leading-snug">Admin locks itself again after 2 minutes without use.</p>
      </div>
    </div>);
}

function ChangePinDialog({''')

sub('''  const [pinOpen, setPinOpen] = useState(false);''', '''  const [pinOpen, setPinOpen] = useState(false);
  const [adminAllowed, setAdminAllowed] = useState(false);   // signed in as an admin (may be in Rota only mode)
  const [modeAsk, setModeAsk] = useState(false), [unlockOpen, setUnlockOpen] = useState(false);
  const lastAct = useRef(Date.now());''')

sub('''  // Bookings accepted or marked paid by Rota Leads reach Sponsorships and Donors through an admin's app''',
'''  // Admin lock: Rota only shows the app as a Rota Lead sees it; Admin needs the PIN again
  const lockAdmin = msg => { setUserRole("rota-lead"); setTopTab("Rota"); setSubTab("Rota Calendar"); setUnlockOpen(false); if (msg) showToast(msg); };
  const openAdmin = () => { lastAct.current = Date.now(); setUserRole("admin"); setTopTab("Admin"); setSubTab("Dashboard"); setUnlockOpen(false); setModeAsk(false); };
  useEffect(() => {
    if (!adminAllowed || userRole !== "admin") return;
    lastAct.current = Date.now();
    const touch = () => { lastAct.current = Date.now(); };
    const evs = ["pointerdown", "keydown", "wheel", "touchstart", "scroll"];
    evs.forEach(e => window.addEventListener(e, touch, { passive: true, capture: true }));
    const check = () => { if (Date.now() - lastAct.current > ADMIN_IDLE_MS) lockAdmin("🔒 Admin locked after 2 minutes without use — Rota only"); };
    const iv = setInterval(check, 5000);
    const vis = () => { if (document.visibilityState === "visible") check(); };
    document.addEventListener("visibilitychange", vis);
    return () => { evs.forEach(e => window.removeEventListener(e, touch, { capture: true })); clearInterval(iv); document.removeEventListener("visibilitychange", vis); };
  }, [adminAllowed, userRole]);
  // Bookings accepted or marked paid by Rota Leads reach Sponsorships and Donors through an admin's app''')

sub('''          setUserRole(role);
          if (role === "admin") { setTopTab("Admin"); setSubTab("Dashboard"); }
          else if (role === "rota-lead") { setTopTab("Rota"); setSubTab("Rota Calendar"); }''',
'''          // an admin starts in Rota only and chooses; Admin was just unlocked by the PIN they typed
          setAdminAllowed(role === "admin");
          setUserRole(role === "admin" ? "rota-lead" : role);
          if (role === "admin") { setTopTab("Rota"); setSubTab("Rota Calendar"); setModeAsk(true); }
          else if (role === "rota-lead") { setTopTab("Rota"); setSubTab("Rota Calendar"); }''')

sub('''              {pinOpen && <ChangePinDialog name={userName} roleLabel={roleBadge.label} onClose={() => setPinOpen(false)} showToast={showToast}/>}''',
'''              {pinOpen && <ChangePinDialog name={userName} roleLabel={roleBadge.label} onClose={() => setPinOpen(false)} showToast={showToast}/>}
              {adminAllowed && (isAdmin
                ? <button onClick={() => lockAdmin("🔒 Rota only — Admin and Finance locked")} title="Lock Admin and Finance (Rota only)"
                    className="h-9 px-2.5 flex items-center gap-1 rounded-full bg-white/10 border border-white/20 text-indigo-100 hover:bg-white/20 hover:text-white flex-shrink-0 text-xs font-bold">🔒<span className="hidden sm:inline">Rota only</span></button>
                : <button onClick={() => setUnlockOpen(true)} title="Open Admin (PIN needed)"
                    className="h-9 px-2.5 flex items-center gap-1 rounded-full bg-amber-400 text-amber-950 hover:bg-amber-300 flex-shrink-0 text-xs font-bold">🔐<span className="hidden sm:inline">Admin</span></button>)}
              {unlockOpen && <AdminUnlockDialog user={currentUser || {}} members={members} onClose={() => setUnlockOpen(false)} onOk={() => { openAdmin(); showToast("🔐 Admin open — locks after 2 minutes without use"); }}/>}
              {modeAsk && <AdminModeChooser name={userName} onPick={m => { setModeAsk(false); if (m === "admin") openAdmin(); }}/>}''')
open(p, "w").write(s); print("ok")
