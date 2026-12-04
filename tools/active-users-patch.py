# Active users (admins only). Every signed-in app calls rota_presence every 30s
# while on screen (supabase/active-users.sql); for admins it returns who was seen
# in the last hour. The header shows a "🟢 N online" pill; tapping it lists
# who is online now (seen in the last 2 minutes) and who was here earlier.
# If the SQL hasn't been run yet the call fails quietly and no pill shows.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, new)

# 1. Component, placed before App's helpers
sub('''// ─── Supabase DB helper ''', '''// ─── Active users (admin header pill) ────────────────────────────────────────
const ONLINE_SECS = 120;   // seen within 2 minutes = online now
const agoText = sec => sec < ONLINE_SECS ? "now" : sec < 3600 ? Math.round(sec / 60) + " min ago" : "1 hr ago";
function ActiveUsers({ users }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  useEffect(() => {
    if (!open) return;
    const close = e => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    document.addEventListener("pointerdown", close);
    return () => document.removeEventListener("pointerdown", close);
  }, [open]);
  if (!users) return null;
  const now = users.filter(u => u.secondsAgo < ONLINE_SECS), earlier = users.filter(u => u.secondsAgo >= ONLINE_SECS);
  const row = u => (
    <div key={u.id} className="flex items-center gap-2 px-3 py-2">
      <span className={"w-2 h-2 rounded-full flex-shrink-0 " + (u.secondsAgo < ONLINE_SECS ? "bg-emerald-500" : "bg-slate-300")}/>
      <span className="flex-1 min-w-0 truncate text-sm text-slate-800 font-medium">{u.name}</span>
      <span className="text-[11px] text-slate-500 whitespace-nowrap">{u.isAdmin ? "Admin · " : ""}{roleLabel(u.role)}</span>
      <span className="text-[11px] text-slate-400 w-14 text-right whitespace-nowrap">{agoText(u.secondsAgo)}</span>
    </div>
  );
  return (
    <div className="relative" ref={ref}>
      <button onClick={() => setOpen(!open)} title="Who is using the app"
        className="flex items-center gap-1.5 text-xs font-semibold bg-indigo-800 bg-opacity-60 border border-indigo-500 rounded-full px-2.5 py-1 hover:bg-indigo-600 whitespace-nowrap">
        <span className="relative flex w-2 h-2"><span className="absolute inline-flex w-full h-full rounded-full bg-emerald-400 opacity-60 animate-ping"/><span className="relative inline-flex w-2 h-2 rounded-full bg-emerald-400"/></span>
        {now.length}<span className="hidden sm:inline"> online</span>
      </button>
      {open && (
        <div className="absolute right-0 mt-2 w-72 max-w-[calc(100vw-1.5rem)] bg-white text-slate-800 rounded-2xl shadow-xl border border-slate-200 overflow-hidden z-50">
          <div className="px-3 py-2 text-xs font-bold text-slate-500 uppercase tracking-wider bg-slate-50 border-b border-slate-100">Online now · {now.length}</div>
          <div className="divide-y divide-slate-100 max-h-64 overflow-y-auto">
            {now.length ? now.map(row) : <div className="px-3 py-2 text-sm text-slate-400">No one else right now</div>}
          </div>
          {earlier.length > 0 && <>
            <div className="px-3 py-2 text-xs font-bold text-slate-500 uppercase tracking-wider bg-slate-50 border-y border-slate-100">Earlier this hour · {earlier.length}</div>
            <div className="divide-y divide-slate-100 max-h-48 overflow-y-auto">{earlier.map(row)}</div>
          </>}
          <div className="px-3 py-2 text-[11px] text-slate-400 border-t border-slate-100">Online = app open on screen in the last 2 minutes. Only admins see this.</div>
        </div>
      )}
    </div>
  );
}

// ─── Supabase DB helper ''')

# 2. Heartbeat in App (every user pings; admins get the list back)
sub('''  // This year's weeks, plus next year's''', '''  // Presence: tell the server this app is on screen; admins get who else is
  const [onlineUsers, setOnlineUsers] = useState(null);
  useEffect(() => {
    if (!userRole || !isConfigured()) return;
    let stopped = false;
    const ping = async () => {
      if (stopped || document.visibilityState !== "visible" || !DB.token) return;
      try {
        const res = await DB.rpc("rota_presence", { p_token: DB.token });
        if (!stopped && res && Array.isArray(res.users)) setOnlineUsers(userRole === "admin" ? res.users : null);
      } catch (e) { /* SQL not installed yet, or offline: no pill */ }
    };
    ping();
    const t = setInterval(ping, 30 * 1000);
    const onShow = () => { if (document.visibilityState === "visible") ping(); };
    document.addEventListener("visibilitychange", onShow);
    return () => { stopped = true; clearInterval(t); document.removeEventListener("visibilitychange", onShow); setOnlineUsers(null); };
  }, [userRole]);

  // This year's weeks, plus next year's''')

# 3. Pill in the header, next to the signed-in name (admins only)
sub('''            <div className="flex items-center gap-2 flex-shrink-0">
              <div className="text-right">
                <div className="text-xs md:text-sm font-bold text-white leading-tight">{roleBadge.icon}''',
'''            <div className="flex items-center gap-2 flex-shrink-0">
              {isAdmin && <ActiveUsers users={onlineUsers}/>}
              <div className="text-right">
                <div className="text-xs md:text-sm font-bold text-white leading-tight">{roleBadge.icon}''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
