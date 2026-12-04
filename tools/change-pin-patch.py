# Tap your name (top right) → a small "Change PIN" window: current PIN, new PIN,
# confirm. Checked and saved on the server by rota_change_pin
# (supabase/change-pin.sql); other devices are signed out.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:90]
    s = s.replace(old, new)

# Component, next to the online-users pill
sub('''// ─── Supabase DB helper ''', '''// ─── Change my PIN (opened from the user chip) ──────────────────────────────
function ChangePinDialog({ name, roleLabel: role, onClose, showToast }) {
  const [cur, setCur] = useState(""), [pin1, setPin1] = useState(""), [pin2, setPin2] = useState("");
  const [busy, setBusy] = useState(false), [err, setErr] = useState("");
  const digits = v => v.replace(/\\D/g, "").slice(0, 8);
  const problem = !cur ? "Enter your current PIN" : pin1.length < 4 ? "The new PIN must be 4 to 8 digits"
    : pin1 !== pin2 ? "The two new PINs don't match" : pin1 === cur ? "Choose a PIN different from the current one" : "";
  const save = async () => {
    if (problem) { setErr(problem); return; }
    setBusy(true); setErr("");
    try {
      const res = await DB.rpc("rota_change_pin", { p_token: DB.token, p_current: cur, p_new: pin1 });
      if (res && res.ok) { showToast("PIN changed — use it next time you sign in"); onClose(); return; }
      setErr((res && res.error) || "Couldn't change the PIN");
    } catch (e) {
      setErr(/404|rota_change_pin/.test(e.message || "") ? "Changing your PIN isn't switched on yet — please ask the admin" : "Couldn't reach the server — check the connection");
    }
    setBusy(false);
  };
  const ic = "w-full border border-slate-200 rounded-xl px-3 py-2.5 text-base tracking-widest text-center focus:outline-none focus:ring-2 focus:ring-indigo-300";
  return (
    <div className="fixed inset-0 z-[60] bg-black/40 flex items-end sm:items-center justify-center p-3" onClick={onClose}>
      <div className="bg-white text-slate-800 rounded-2xl shadow-2xl w-full max-w-sm p-5 space-y-3" onClick={e => e.stopPropagation()}>
        <div className="flex items-start gap-3">
          <div className="flex-1 min-w-0">
            <h3 className="font-bold text-lg">🔑 Change PIN</h3>
            <p className="text-xs text-slate-500 truncate">{name} · {role}</p>
          </div>
          <button onClick={onClose} aria-label="Close" className="w-8 h-8 rounded-full hover:bg-slate-100 text-slate-400 text-lg leading-none">×</button>
        </div>
        <label className="block text-xs font-semibold text-slate-600">Current PIN
          <input type="password" inputMode="numeric" autoComplete="current-password" autoFocus value={cur} onChange={e => setCur(digits(e.target.value))} className={ic}/></label>
        <label className="block text-xs font-semibold text-slate-600">New PIN (4–8 digits)
          <input type="password" inputMode="numeric" autoComplete="new-password" value={pin1} onChange={e => setPin1(digits(e.target.value))} className={ic}/></label>
        <label className="block text-xs font-semibold text-slate-600">New PIN again
          <input type="password" inputMode="numeric" autoComplete="new-password" value={pin2} onChange={e => setPin2(digits(e.target.value))}
            onKeyDown={e => { if (e.key === "Enter") save(); }} className={ic}/></label>
        {err && <div className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
        <div className="flex gap-2 pt-1">
          <button onClick={onClose} className="flex-1 bg-slate-100 text-slate-600 rounded-xl py-2.5 text-sm font-semibold">Cancel</button>
          <button onClick={save} disabled={busy} className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl py-2.5 text-sm font-bold disabled:opacity-60">{busy ? "Saving…" : "Change PIN"}</button>
        </div>
        <p className="text-[11px] text-slate-400">Your other phones and computers will be signed out.</p>
      </div>
    </div>
  );
}

// ─── Supabase DB helper ''')

# State in App
sub('''  const userName = currentUser?.name || "Admin";''', '''  const userName = currentUser?.name || "Admin";
  const canChangePin = isConfigured() && !!(currentUser && currentUser.memberId);''')
sub('''  // Presence: tell the server this app is on screen; admins get who else is''', '''  const [pinOpen, setPinOpen] = useState(false);
  // Presence: tell the server this app is on screen; admins get who else is''')

# The chip becomes a button
sub('''              <div className="h-9 flex items-center gap-2 pl-1 pr-3 rounded-full bg-white/10 border border-white/20 min-w-0" title={userName + " · " + roleBadge.label}>''',
    '''              <button onClick={() => canChangePin && setPinOpen(true)} disabled={!canChangePin} title={canChangePin ? "Change your PIN" : userName + " · " + roleBadge.label}
                className="h-9 flex items-center gap-2 pl-1 pr-3 rounded-full bg-white/10 border border-white/20 min-w-0 text-left enabled:hover:bg-white/20">''')
sub('''                  <span className={"text-[10px] md:text-[11px] font-semibold mt-0.5 truncate " + roleBadge.role}>{roleBadge.label}</span>
                </span>
              </div>''', '''                  <span className={"text-[10px] md:text-[11px] font-semibold mt-0.5 truncate " + roleBadge.role}>{roleBadge.label}</span>
                </span>
              </button>
              {pinOpen && <ChangePinDialog name={userName} roleLabel={roleBadge.label} onClose={() => setPinOpen(false)} showToast={showToast}/>}''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
