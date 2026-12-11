#!/usr/bin/env python3
"""Approve & merge duplicates (supabase/member-merge.sql).

Someone already in Members (e.g. a Rota Lead with no email) who registers in the
app gets a second, Volunteer record. The approval card now spots a likely match
(same name, phone or email) and offers "Approve & merge"; Members (admins) lists
possible duplicates with Merge / Not the same. The kept record keeps its role;
the duplicate's email, PIN, security question and history move onto it.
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

# ── 1. Helpers ───────────────────────────────────────────────────────────────
sub("""const roleLabel = r => r==="primary" ? "Rota Lead" : r==="secondary" ? "Secondary" : r==="volunteer" ? "Volunteer" : (r||"");""",
    """const roleLabel = r => r==="primary" ? "Rota Lead" : r==="secondary" ? "Secondary" : r==="volunteer" ? "Volunteer" : (r||"");
// ─── Duplicate members (supabase/member-merge.sql) ──────────────────────────
// Same name, phone (last 10 digits) or email. notDup:[ids] marks pairs an admin said differ.
const dupName = v => String(v || "").toLowerCase().replace(/[^a-z\\u0080-\\uffff]+/g, " ").trim();
const dupPhone = v => { const d = String(v || "").replace(/\\D/g, ""); return d.length >= 10 ? d.slice(-10) : ""; };
const sameMember = (a, b) => a.id !== b.id && !(a.notDup || []).includes(b.id) && !(b.notDup || []).includes(a.id)
  && ((dupName(a.name) && dupName(a.name) === dupName(b.name))
    || (dupPhone(a.phone) && dupPhone(a.phone) === dupPhone(b.phone))
    || (a.email && b.email && a.email.trim().toLowerCase() === b.email.trim().toLowerCase()));
const memberRank = m => (m.isAdmin ? 10 : 0) + (m.role === "primary" ? 3 : m.role === "secondary" ? 2 : 1) + (m.approved === false || m.approved === "rejected" ? -20 : 0);
const memberTag = m => [m.isAdmin ? "Admin" : "", roleLabel(m.role), m.email || "no email", m.approved === false ? "awaiting approval" : ""].filter(Boolean).join(" · ");
// Moves `from` into `into` on the server, then reloads the data
const mergeMembers = async (fromId, intoId, showToast) => {
  try {
    const r = await DB.rpc("rota_merge_member", { p_token: DB.token, p_from: fromId, p_into: intoId });
    if (r && r.error) { showToast(r.error === "session" ? "Session expired — please sign in again" : r.error, "error"); return false; }
    showToast("Merged — " + ((r && r.member && r.member.name) || "member") + " can sign in with the email and PIN they registered with");
    window.dispatchEvent(new Event("rota-refresh"));
    return true;
  } catch (e) {
    showToast(/404|rota_merge_member/.test(e.message) ? "Merging isn't set up yet — run supabase/member-merge.sql in Supabase" : e.message, "error");
    return false;
  }
};
function MergeConfirm({ keep, drop, onDone, onCancel, showToast, approving }) {
  const [busy, setBusy] = useState(false);
  return (
    <div className="mt-2 p-3 rounded-xl border border-indigo-200 bg-indigo-50 text-xs text-slate-700 space-y-2">
      <p><b>Keep {keep.name}</b> ({memberTag(keep)}) and fold in {approving ? "this registration" : <b>{drop.name}</b>} ({memberTag(drop)}).</p>
      <p>{keep.name} keeps their role. The registration's email, PIN and security question move across, along with any rota entries and requests. The duplicate record is then removed.</p>
      <div className="flex gap-2">
        <button disabled={busy} onClick={async () => { setBusy(true); const ok = await mergeMembers(drop.id, keep.id, showToast); setBusy(false); if (ok) onDone(); }}
          className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold px-3 py-1.5 rounded-lg disabled:opacity-50">{busy ? "Merging…" : approving ? "✓ Approve & merge" : "Merge"}</button>
        <button onClick={onCancel} className="border border-slate-300 bg-white px-3 py-1.5 rounded-lg">Cancel</button>
      </div>
    </div>);
}""")

# ── 2. Data reloads after a merge ────────────────────────────────────────────
sub("""    const t = setInterval(refresh, 45 * 1000);
    document.addEventListener("visibilitychange", onShow);
    window.addEventListener("focus", onShow);
    return () => { clearInterval(t); document.removeEventListener("visibilitychange", onShow); window.removeEventListener("focus", onShow); };
  }, [userRole]);""", """    const t = setInterval(refresh, 45 * 1000);
    document.addEventListener("visibilitychange", onShow);
    window.addEventListener("focus", onShow);
    window.addEventListener("rota-refresh", refresh);
    return () => { clearInterval(t); document.removeEventListener("visibilitychange", onShow); window.removeEventListener("focus", onShow); window.removeEventListener("rota-refresh", refresh); };
  }, [userRole]);""")

# ── 3. Registration Requests: spot the existing member ───────────────────────
sub("""  var approveMember = function(id) {""",
    """  var [mergeAsk, setMergeAsk] = useState(null);   // id of the registration being merged
  var existingFor = function(m) { return (members||[]).filter(function(x){ return x.approved !== false && x.approved !== "rejected" && sameMember(m, x); })
    .sort(function(a, b){ return memberRank(b) - memberRank(a); })[0]; };
  var approveMember = function(id) {""")
sub("""                    <div className="text-xs text-amber-600 mt-1 font-medium">⏳ Pending approval</div>
                  </div>
                  <div className="flex gap-2 flex-shrink-0">
                    <button onClick={function(){approveMember(m.id);}}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold px-3 py-1.5 rounded-lg">✓ Approve</button>""",
    """                    <div className="text-xs text-amber-600 mt-1 font-medium">⏳ Pending approval</div>
                    {existingFor(m) && <div className="mt-2 text-xs bg-white border border-indigo-200 rounded-lg px-2.5 py-1.5 text-indigo-800">
                      🔗 Looks like existing member <b>{existingFor(m).name}</b> ({memberTag(existingFor(m))}).
                      {mergeAsk !== m.id && <button onClick={function(){ setMergeAsk(m.id); }} className="ml-1 font-bold underline">Approve & merge</button>}
                    </div>}
                    {mergeAsk === m.id && existingFor(m) && <MergeConfirm keep={existingFor(m)} drop={m} approving showToast={showToast}
                      onDone={function(){ setMergeAsk(null); }} onCancel={function(){ setMergeAsk(null); }}/>}
                  </div>
                  <div className="flex gap-2 flex-shrink-0">
                    <button onClick={function(){approveMember(m.id);}}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold px-3 py-1.5 rounded-lg">{existingFor(m) ? "✓ Approve as new" : "✓ Approve"}</button>""")

# ── 4. Members: possible duplicates (admins) ─────────────────────────────────
sub("""function MDMembers({ members, upMembers, showToast, config={}, visitors=[], upVisitors=null }) {""",
    """function MDMembers({ members, upMembers, showToast, config={}, visitors=[], upVisitors=null, isAdmin=false }) {
  // Possible duplicates: keep the higher role (then the older record), fold in the other
  const [dupAsk, setDupAsk] = useState(null);
  const dupPairs = [];
  if (isAdmin) members.forEach((a, i) => members.forEach((b, j) => {
    if (j <= i || a.approved === "rejected" || b.approved === "rejected" || !sameMember(a, b)) return;
    const keepA = memberRank(a) !== memberRank(b) ? memberRank(a) > memberRank(b) : true;   // same rank: the older record (sign-ups are added last)
    dupPairs.push(keepA ? { keep: a, drop: b } : { keep: b, drop: a });
  }));
  const notSame = p => { upMembers(members.map(x => x.id === p.keep.id ? { ...x, notDup: [...new Set([...(x.notDup || []), p.drop.id])] } : x)); showToast("Marked as different people"); };""")
sub("""      <div className="md:col-span-3 order-1 space-y-3">
        <button onClick={()=>setListOpen(!listOpen)}""",
    """      <div className="md:col-span-3 order-1 space-y-3">
        {dupPairs.length > 0 && <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 space-y-2">
          <div className="font-bold text-amber-800 text-sm">⚠️ Possible duplicates ({dupPairs.length})</div>
          <p className="text-xs text-amber-700">Usually someone already in Members who registered in the app as well. They'll sign in to whichever record has their email.</p>
          {dupPairs.map(p => { const k = p.keep.id + "|" + p.drop.id; return (
            <div key={k} className="bg-white rounded-xl border border-amber-100 px-3 py-2 text-xs">
              <div className="flex flex-wrap items-center gap-2">
                <span className="flex-1 min-w-0"><b>{p.keep.name}</b> <span className="text-slate-500">({memberTag(p.keep)})</span> and <b>{p.drop.name}</b> <span className="text-slate-500">({memberTag(p.drop)})</span></span>
                {dupAsk !== k && <><button onClick={() => setDupAsk(k)} className="bg-indigo-600 text-white font-bold px-3 py-1 rounded-lg">Merge</button>
                  <button onClick={() => notSame(p)} className="border border-slate-300 px-3 py-1 rounded-lg">Not the same</button></>}
              </div>
              {dupAsk === k && <MergeConfirm keep={p.keep} drop={p.drop} showToast={showToast} onDone={() => setDupAsk(null)} onCancel={() => setDupAsk(null)}/>}
            </div>); })}
        </div>}
        <button onClick={()=>setListOpen(!listOpen)}""")
sub("""      {section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config}""",
    """      {section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config} isAdmin={userRole==="admin"}""")

P.write_text(s)
print("member merge patch applied")
