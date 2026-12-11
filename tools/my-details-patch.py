#!/usr/bin/env python3
"""Members invited by the admin sign in with their user name and the PIN they were given.
While their full name, email or phone is missing, "Your details" opens after sign-in:
user name shown greyed out (only an admin changes it), they fill in full name, email,
phone, area and city. Reopened any time from their name at the top (Change PIN window).
"""
import pathlib, sys

P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()

def sub(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f"expected {count} match(es), found {n}: {old[:80]!r}")
    s = s.replace(old, new)

# ── 1. The window ────────────────────────────────────────────────────────────
sub("""function ChangePinDialog({ name, roleLabel: role, onClose, showToast }) {""",
    """function MyDetailsDialog({ me, members = [], upMembers, onClose, onLater, showToast, first }) {
  const [f, setF] = useState({ fullName: me.fullName || "", email: me.email || "", phone: me.phone || "", area: me.area || "", city: me.city || "" });
  const [err, setErr] = useState("");
  const set = (k, v) => { setF({ ...f, [k]: v }); setErr(""); };
  const save = () => {
    const email = f.email.trim().toLowerCase();
    if (!f.fullName.trim()) return setErr("Please enter your full name");
    if (!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(email)) return setErr("Please enter a valid email address");
    if (f.phone.replace(/\\D/g, "").length < 10) return setErr("Please enter your phone number");
    if (members.some(m => m.id !== me.id && (m.email || "").trim().toLowerCase() === email)) return setErr("Another member already uses that email — please use your own, or ask the admin");
    upMembers(members.map(m => m.id === me.id ? { ...m, fullName: f.fullName.trim(), email, phone: f.phone.trim(), area: f.area.trim(), city: f.city.trim(), detailsDone: true } : m));
    showToast("Your details are saved");
    onClose();
  };
  const ic = "mt-1 w-full border border-slate-200 rounded-lg px-3 py-2 text-sm font-normal focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white";
  return (
    <div className="fixed inset-0 z-[60] bg-black/40 flex items-start sm:items-center justify-center px-3 pt-10 sm:p-3">
      <div className="bg-white text-slate-800 rounded-2xl shadow-2xl w-full max-w-sm p-4 space-y-2.5 max-h-[calc(100dvh-4rem)] overflow-y-auto">
        <div className="flex items-start gap-3">
          <div className="flex-1 min-w-0">
            <h3 className="font-bold text-base">👤 {first ? "Welcome, " + me.name + " — your details" : "My details"}</h3>
            <p className="text-xs text-slate-500">{first ? "Please check and fill in your details. You only need to do this once." : "Keep your contact details up to date."}</p>
          </div>
          {!first && <button onClick={onClose} aria-label="Close" className="w-8 h-8 rounded-full hover:bg-slate-100 text-slate-400 text-lg leading-none">×</button>}
        </div>
        <label className="block text-xs font-semibold text-slate-600">User name
          <div className="mt-1 w-full border border-slate-200 rounded-lg px-3 py-2 text-sm font-normal bg-slate-100 text-slate-500">{me.name}</div>
          <span className="block text-[11px] font-normal text-slate-400 mt-0.5">How you sign in and appear on the rota. Only the admin can change it.</span></label>
        <label className="block text-xs font-semibold text-slate-600">Full name *<input value={f.fullName} onChange={e => set("fullName", e.target.value)} placeholder="e.g. Priya Lakshmi Sharma" className={ic}/></label>
        <label className="block text-xs font-semibold text-slate-600">Email *<input type="email" value={f.email} onChange={e => set("email", e.target.value)} placeholder="your@email.com" className={ic}/></label>
        <label className="block text-xs font-semibold text-slate-600">Phone *<input type="tel" value={f.phone} onChange={e => set("phone", e.target.value)} placeholder="e.g. 07700 900000" className={ic}/></label>
        <div className="grid grid-cols-2 gap-2">
          <label className="block text-xs font-semibold text-slate-600">Area<input value={f.area} onChange={e => set("area", e.target.value)} className={ic}/></label>
          <label className="block text-xs font-semibold text-slate-600">Town / city<input value={f.city} onChange={e => set("city", e.target.value)} className={ic}/></label>
        </div>
        {err && <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
        <div className="flex gap-2 pt-0.5">
          <button onClick={first ? onLater : onClose} className="flex-1 bg-slate-100 text-slate-600 rounded-lg py-2 text-sm font-semibold">{first ? "Later" : "Cancel"}</button>
          <button onClick={save} className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg py-2 text-sm font-bold">Save</button>
        </div>
        <p className="text-[11px] text-slate-400 leading-snug">You can sign in with your user name or this email, and your PIN.</p>
      </div>
    </div>);
}

function ChangePinDialog({ name, roleLabel: role, onClose, showToast, onDetails }) {""")
sub("""            <h3 className="font-bold text-base">🔑 Change PIN</h3>
            <p className="text-xs text-slate-500 truncate">{name} · {role}</p>
          </div>""", """            <h3 className="font-bold text-base">🔑 Change PIN</h3>
            <p className="text-xs text-slate-500 truncate">{name} · {role}</p>
            {onDetails && <button onClick={onDetails} className="mt-1 text-xs font-semibold text-indigo-600 underline">👤 My details (name, email, phone)</button>}
          </div>""")

# ── 2. App: open it after sign-in while details are missing ──────────────────
sub("""  const [pinOpen, setPinOpen] = useState(false);""",
    """  const [pinOpen, setPinOpen] = useState(false);
  const [detailsOpen, setDetailsOpen] = useState(false);   // "My details" from the header
  const [detailsLater, setDetailsLater] = useState(() => { try { return sessionStorage.getItem("rota-details-later") === "1"; } catch (e) { return false; } });""")
sub("""  const canChangePin = isConfigured() && !!(currentUser && currentUser.memberId);""",
    """  const canChangePin = isConfigured() && !!(currentUser && currentUser.memberId);
  const meRec = currentUser && currentUser.memberId ? members.find(m => m.id === currentUser.memberId) : null;
  const detailsMissing = !!(meRec && canChangePin && !meRec.detailsDone && (!(meRec.fullName || "").trim() || !(meRec.email || "").trim() || !(meRec.phone || "").trim()));""")
sub("""              {pinOpen && <ChangePinDialog name={userName} roleLabel={roleBadge.label} onClose={() => setPinOpen(false)} showToast={showToast}/>}""",
    """              {pinOpen && <ChangePinDialog name={userName} roleLabel={roleBadge.label} onClose={() => setPinOpen(false)} showToast={showToast}
                onDetails={meRec ? () => { setPinOpen(false); setDetailsOpen(true); } : null}/>}
              {meRec && (detailsOpen || (detailsMissing && !detailsLater)) && <MyDetailsDialog me={meRec} members={members} upMembers={upMembers} showToast={showToast}
                first={!detailsOpen} onClose={() => setDetailsOpen(false)}
                onLater={() => { try { sessionStorage.setItem("rota-details-later", "1"); } catch (e) {} setDetailsLater(true); }}/>}""")

P.write_text(s)
print("my details patch applied")
