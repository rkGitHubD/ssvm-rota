#!/usr/bin/env python3
"""Registration as a request; the admin says who it is (supabase/register-link.sql).

* Takes out the Release 1.2 merge screens (member-merge-patch.py), keeping only its
  "rota-refresh" data reload.
* Requests (admins): "🔑 New registrations" — choose who it is (an existing member,
  pre-selected when phone/email/name match, or a new volunteer), Approve / Decline.
  Linked people sign in to the existing record: same id, name and role.
  Counted in the Requests badge.
* After Register: says the admin will link them to their existing details.
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = ROOT / "Index.html"
s = P.read_text()

def sub(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f"expected {count} match(es), found {n}: {old[:80]!r}")
    s = s.replace(old, new)

# ── 1. Undo the merge screens: replay member-merge-patch.py backwards ────────
pairs = []
src = (ROOT / "tools" / "member-merge-patch.py").read_text()
src = src.replace("def sub(", "def _unused(").replace("s = P.read_text()", "s = ''").replace("P.write_text(s)", "").replace("print(\"member merge patch applied\")", "")
exec(compile(src, "member-merge-patch.py", "exec"), {"__file__": str(ROOT / "tools" / "member-merge-patch.py"),
     "sub": lambda old, new, count=1: pairs.append((old, new))})
for old, new in reversed(pairs):
    if 'window.addEventListener("rota-refresh", refresh);' in new:
        continue                      # keep: reloads the data on request
    sub(new, old)

# ── 2. App: waiting sign-in requests, for admins ─────────────────────────────
sub("""  const pendingApprovals = members.filter(function(m){return m.approved===false;}).length;""",
    """  const pendingApprovals = members.filter(function(m){return m.approved===false;}).length + (isAdmin ? claims.length : 0);""")
sub("""  const isAdmin      = userRole === "admin";""",
    """  const isAdmin      = userRole === "admin";
  // Registrations waiting for an admin (supabase/register-link.sql)
  const [claims, setClaims] = useState([]);
  const loadClaims = React.useCallback(() => {
    if (!isAdmin || !isConfigured() || !DB.token) { setClaims([]); return; }
    DB.rpc("rota_signups_list", { p_token: DB.token }).then(r => setClaims(r && Array.isArray(r.items) ? r.items : [])).catch(() => setClaims([]));
  }, [isAdmin]);
  useEffect(() => {
    loadClaims();
    if (!isAdmin) return;
    const t = setInterval(loadClaims, 60 * 1000);
    window.addEventListener("rota-refresh", loadClaims);
    return () => { clearInterval(t); window.removeEventListener("rota-refresh", loadClaims); };
  }, [isAdmin, loadClaims]);""")
sub("""        {subTab==="Requests"     && canManage && <RequestsInbox rotas={rotas}""",
    """        {subTab==="Requests"     && canManage && <RequestsInbox claims={isAdmin ? claims : []} reloadClaims={loadClaims} rotas={rotas}""")

# ── 3. Requests: the cards ───────────────────────────────────────────────────
sub("""function RequestsInbox({ rotas,""", """function SignupRequests({ claims = [], members = [], showToast, reload }) {
  const [busy, setBusy] = useState(""), [pick, setPick] = useState({}), [uname, setUname] = useState({});
  if (!claims.length) return null;
  const sorted = members.filter(m => m.approved !== "rejected").slice().sort((a, b) => (a.name || "").localeCompare(b.name || ""));
  const act = async (c, action) => {
    const who = action === "link" ? members.find(x => x.id === pick[c.id]) : null;
    setBusy(c.id);
    try {
      const r = await DB.rpc("rota_signup_resolve", { p_token: DB.token, p_id: c.id, p_action: action, p_member: who ? who.id : null,
                                                      p_username: action === "new" ? (c.id in uname ? uname[c.id] : c.name.split(" ")[0]).trim() : null });
      if (r && r.error) showToast(r.error === "session" ? "Session expired — please sign in again" : r.error, "error");
      else showToast(action === "link" ? c.email + " now signs in as " + who.name + " (" + roleLabel(who.role) + ")"
                   : action === "new" ? c.name + " added as a new volunteer" : "Registration declined");
      if (r && r.error) { setBusy(""); return; }
    } catch (e) { showToast(e.message, "error"); }
    setBusy(""); reload(); window.dispatchEvent(new Event("rota-refresh"));
  };
  return (
    <div className="bg-white rounded-2xl border border-indigo-200 shadow-sm overflow-hidden">
      <div className="px-5 py-3 border-b border-indigo-100 bg-indigo-50 flex items-center gap-2">
        <span className="text-lg">🔑</span>
        <span className="font-bold text-slate-800">New registrations</span>
        <span className="bg-indigo-600 text-white text-xs font-bold px-2 py-0.5 rounded-full">{claims.length}</span>
      </div>
      <p className="px-5 pt-3 text-xs text-slate-500">Choose who each person is. If they're already in Members, they sign in to that record: the user name, role and rota places stay exactly as you set them, and their full name, email, phone and PIN are added.</p>
      <div className="divide-y divide-slate-100">
        {claims.map(c => { const sel = c.id in pick ? pick[c.id] : (c.suggest || ""); const m = members.find(x => x.id === sel); return (
          <div key={c.id} className="px-5 py-4 space-y-2">
            <div className="text-sm"><span className="text-xs text-slate-400">Full name </span><b>{c.name}</b> <span className="text-slate-500">· {c.email}{c.phone ? " · " + c.phone : ""}{(c.area || c.city) ? " · " + [c.area, c.city].filter(Boolean).join(", ") : ""}</span></div>
            <label className="block text-xs font-semibold text-slate-600">Who is this?
              <select value={sel} onChange={e => setPick({ ...pick, [c.id]: e.target.value })} className="mt-1 block w-full sm:w-96 border border-slate-300 rounded-lg px-2 py-1.5 text-sm bg-white font-normal">
                <option value="">— choose —</option>
                <option value="__new">➕ A new volunteer</option>
                {sorted.map(x => <option key={x.id} value={x.id}>{x.name} — {[x.isAdmin ? "Admin" : "", roleLabel(x.role), x.email ? "has sign-in " + x.email : "no sign-in yet"].filter(Boolean).join(" · ")}{x.id === c.suggest ? "  (possible match)" : ""}</option>)}
              </select>
            </label>
            {m && <p className="text-xs text-indigo-800">They'll sign in as <b>{m.name}</b> ({[m.isAdmin ? "Admin" : "", roleLabel(m.role)].filter(Boolean).join(" · ")}){m.email ? " — replaces the email " + m.email : ""}.</p>}
            {sel === "__new" && <label className="block text-xs font-semibold text-slate-600">User name for this new volunteer (what they sign in with and appear as on the rota)
              <input value={c.id in uname ? uname[c.id] : c.name.split(" ")[0]} onChange={e => setUname({ ...uname, [c.id]: e.target.value })}
                className="mt-1 block w-full sm:w-64 border border-slate-300 rounded-lg px-2 py-1.5 text-sm bg-white font-normal"/></label>}
            <div className="flex flex-wrap gap-2">
              <button disabled={!!busy || !sel} onClick={() => { if (sel === "__new") act(c, "new"); else { pick[c.id] = sel; act(c, "link"); } }}
                className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold px-3 py-1.5 rounded-lg disabled:opacity-50">✓ Approve{m ? " as " + m.name : sel === "__new" ? " as new volunteer" : ""}</button>
              <button disabled={!!busy} onClick={() => act(c, "decline")} className="bg-red-50 border border-red-200 text-red-600 text-xs font-bold px-3 py-1.5 rounded-lg disabled:opacity-50">✗ Decline</button>
            </div>
          </div>); })}
      </div>
    </div>);
}

function RequestsInbox({ claims = [], reloadClaims = () => {}, rotas,""")
sub("""      {/* ── Registration Requests (admin only) ── */}""",
    """      {isAdmin && <SignupRequests claims={claims} members={members} showToast={showToast} reload={reloadClaims}/>}

      {/* ── Registration Requests (admin only) ── */}""")

# ── 4. After Register ────────────────────────────────────────────────────────
sub("""                <p className="text-sm text-slate-600">Your registration has been sent to the admin for approval.</p>""",
    """                <p className="text-sm text-slate-600">Your registration has been sent to the admin for approval. If you're already on the rota, the admin links it to your existing details, so your user name and role stay as they are.</p>""")
sub("""                  <p>• Admin reviews your request in Master Data</p>
                  <p>• Once approved, sign in with your email and PIN</p>""", """                  <p>• The admin checks your request</p>
                  <p>• Once approved, sign in with your email and PIN</p>""")

# ── 5. Only an admin changes a member's name ─────────────────────────────────
sub("""function MDMembers({ members, upMembers, showToast, config={}, visitors=[], upVisitors=null }) {""",
    """function MDMembers({ members, upMembers, showToast, config={}, visitors=[], upVisitors=null, isAdmin=false }) {""")
sub("""      {section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config}""",
    """      {section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config} isAdmin={userRole==="admin"}""")
sub("""          <Field label="Name * (user name)"  value={form.name}  onChange={v=>setForm({...form,name:v})}  placeholder="e.g. Priya"/>""",
    """          {editId && !isAdmin
            ? <div><label className="text-xs font-medium text-slate-500 mb-1 block">Name (user name)</label>
                <div className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm bg-slate-100 text-slate-600">{form.name}</div>
                <p className="text-[11px] text-slate-400 mt-1">Only an admin can change a member's name.</p></div>
            : <Field label="Name * (user name)"  value={form.name}  onChange={v=>setForm({...form,name:v})}  placeholder="e.g. Priya"/>}""")

P.write_text(s)
print("register link patch applied")
