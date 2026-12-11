#!/usr/bin/env python3
"""Audit log (supabase/audit-log.sql).

App side: AUDIT records screens opened, buttons pressed, fields changed (never
PINs / passwords / security answers), prints, WhatsApp shares, downloads and
admin lock/unlock, in batches through rota_audit_note. The database records
sign-ins, failed sign-ins and every saved change on its own.
Master Data → 🛡 Audit log (admins only): read-only, filter, search, Excel.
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

# ── 1. AUDIT helper, after the DB object ─────────────────────────────────────
sub("""  // Read single key (used for offline fallback only)
  get: (key, fallback) => LS.get(key, fallback),
};
""", r"""  // Read single key (used for offline fallback only)
  get: (key, fallback) => LS.get(key, fallback),
};

// ─── Audit log (supabase/audit-log.sql) ─────────────────────────────────────
// The database records sign-ins, failed sign-ins and every saved change itself.
// The app adds what only the screen knows: screens opened, buttons pressed,
// fields changed, prints, WhatsApp shares and downloads. Sent in small batches;
// who did it is taken from the session on the server. PINs are never sent.
const AUDIT = {
  screen: "", q: [], timer: null, off: false,
  note: (action, detail, area) => {
    if (AUDIT.off || !DB.token || !isConfigured()) return;
    AUDIT.q.push({ action, area: area || AUDIT.screen, detail: String(detail == null ? "" : detail).slice(0, 1000) });
    if (AUDIT.q.length >= 25) AUDIT.flush();
    else if (!AUDIT.timer) AUDIT.timer = setTimeout(() => AUDIT.flush(), 4000);
  },
  flush: (leaving) => {
    clearTimeout(AUDIT.timer); AUDIT.timer = null;
    if (!AUDIT.q.length || !DB.token || AUDIT.off) return Promise.resolve();
    const events = AUDIT.q.splice(0, 50), c = getSupaCfg();
    return fetch(c.url.replace(/\/+$/,"") + "/rest/v1/rpc/rota_audit_note", {
      method: "POST", keepalive: !!leaving,
      headers: { "Content-Type":"application/json", "apikey": c.key, "Authorization": "Bearer " + c.key },
      body: JSON.stringify({ p_token: DB.token, p_events: events }),
    }).then(r => { if (r.status === 404) AUDIT.off = true; }).catch(() => {})
      .then(() => { if (AUDIT.q.length) return AUDIT.flush(leaving); });
  },
  setScreen: name => { if (name && name !== AUDIT.screen) { AUDIT.screen = name; AUDIT.note("Opened screen", "", name); } },
};
const auditText = v => String(v || "").replace(/\s+/g, " ").trim();
// The label a person sees next to a field
const auditFieldName = el => {
  const t = v => auditText(v).replace(/[*:]+$/, "").slice(0, 60);
  if (el.getAttribute("aria-label")) return t(el.getAttribute("aria-label"));
  if (el.id) { const l = document.querySelector('label[for="' + (window.CSS && CSS.escape ? CSS.escape(el.id) : el.id) + '"]'); if (l && t(l.textContent)) return t(l.textContent); }
  const wrap = el.closest("label");
  if (wrap) { const c = wrap.cloneNode(true); c.querySelectorAll("input,select,textarea,option").forEach(x => x.remove()); if (t(c.textContent)) return t(c.textContent); }
  let p = el.parentElement;
  for (let i = 0; p && i < 3; i++, p = p.parentElement) {
    const before = Array.from(p.querySelectorAll("label")).filter(l => !l.contains(el) && (l.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING));
    if (before.length && t(before[before.length - 1].textContent)) return t(before[before.length - 1].textContent);
  }
  return t(el.placeholder || el.name || el.title || "") || "a field";
};
const auditSecret = (el, name) => el.type === "password" || !!el.closest("[data-audit-hide]")
  || /\bpin\b|password|passcode|answer|security|birth|\bdob\b/i.test([name, el.placeholder, el.name, el.autocomplete].join(" "));
if (typeof document !== "undefined" && !window.__auditOn) {
  window.__auditOn = true;
  document.addEventListener("click", e => {
    const el = e.target && e.target.closest && e.target.closest("button, a, [role=button], summary");
    if (!el || !DB.token || (el.tagName === "A" && el.hasAttribute("download"))) return;   // downloads are noted below
    let txt = auditText(el.innerText || el.getAttribute("aria-label") || el.title || "").slice(0, 80);
    if (!txt || /^\d$/.test(txt)) txt = auditText(el.getAttribute("aria-label") || el.title || "") || "(icon)";
    AUDIT.note(el.tagName === "A" ? "Opened link" : "Pressed", txt);
  }, true);
  document.addEventListener("change", e => {
    const el = e.target;
    if (!el || !DB.token || !/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName)) return;
    const name = auditFieldName(el);
    let val;
    if (auditSecret(el, name)) val = "(hidden)";
    else if (el.tagName === "SELECT") val = Array.from(el.selectedOptions || []).map(o => auditText(o.text)).join(", ");
    else if (el.type === "checkbox") val = el.checked ? "ticked" : "unticked";
    else if (el.type === "radio") val = "chosen";
    else if (el.type === "file") val = Array.from(el.files || []).map(f => f.name).join(", ") || "(none)";
    else val = auditText(el.value).slice(0, 120) || "(cleared)";
    AUDIT.note("Changed field", name + " → " + val);
  }, true);
  const open0 = window.open;
  window.open = function(u) {
    try {
      const url = String(u || "");
      if (/wa\.me|whatsapp/i.test(url)) { let txt = ""; try { txt = new URL(url).searchParams.get("text") || ""; } catch (x) {} AUDIT.note("Shared to WhatsApp", txt.slice(0, 500)); }
      else if (/^mailto:/i.test(url)) AUDIT.note("Opened email", url.slice(7, 200));
      else if (!url || url === "about:blank") AUDIT.note("Opened print / PDF view", "");
      else AUDIT.note("Opened link", url.slice(0, 200));
    } catch (x) {}
    return open0.apply(this, arguments);
  };
  const print0 = window.print;
  window.print = function() { AUDIT.note("Printed", document.title); return print0.apply(this, arguments); };
  const aClick = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function() { if (this.download && !AUDIT.noted) AUDIT.note("Downloaded", this.download); AUDIT.noted = false; return aClick.apply(this, arguments); };
  window.addEventListener("pagehide", () => AUDIT.flush(true));
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") AUDIT.flush(true); });
}
""")

# Send what's queued before the session ends
sub("""    if (isConfigured() && DB.token) { try { await DB.rpc("rota_logout", { p_token: DB.token }); } catch(e) {} }""",
    """    if (isConfigured() && DB.token) { await AUDIT.flush(); try { await DB.rpc("rota_logout", { p_token: DB.token }); } catch(e) {} }""")

# ── 2. Screen names ──────────────────────────────────────────────────────────
sub("""  const lockAdmin = msg => { setUserRole("rota-lead");""",
    """  // Audit: which screen is open (Master Data names its own section)
  useEffect(() => { if (userRole && subTab !== "Master Data") AUDIT.setScreen(topTab + " › " + subTab); }, [userRole, topTab, subTab]);
  const lockAdmin = msg => { AUDIT.note("Admin locked", msg || ""); setUserRole("rota-lead");""")
sub("""  const openAdmin = timed => { lastAct.current = Date.now();""",
    """  const openAdmin = timed => { AUDIT.note("Admin opened", timed ? "from Rota only (locks after 2 minutes idle)" : ""); lastAct.current = Date.now();""")

sub("""  const [section, setSection] = useState(() => { const s0 = MD_START.section || "members"; MD_START.section = null; return s0; });
  return (""", """  const [section, setSection] = useState(() => { const s0 = MD_START.section || "members"; MD_START.section = null; return s0; });
  useEffect(() => { const sc = MD_SECTIONS.find(x => x.key === section); AUDIT.setScreen("Master Data › " + (sc ? sc.label.replace(/^\\S+\\s+/, "") : section)); }, [section]);
  return (""")

# ── 3. Master Data section ───────────────────────────────────────────────────
sub("""  { label:"📅 Rota Admin",   style:"text-indigo-700 border-indigo-400", keys:["members","assignments","activities","registers","cash"] },""",
    """  { label:"📅 Rota Admin",   style:"text-indigo-700 border-indigo-400", keys:["members","assignments","activities","registers","cash","audit"] },""")
sub("""  { key:"posters",      label:"🖼 Posters",         desc:"Thank-you poster" },
];""", """  { key:"posters",      label:"🖼 Posters",         desc:"Thank-you poster" },
  { key:"audit",        label:"🛡 Audit log",       desc:"Who did what, when" },
];""")
sub("""              {MD_SECTIONS.filter(s => g.keys.includes(s.key)).map(s=>(""",
    """              {MD_SECTIONS.filter(s => g.keys.includes(s.key) && (s.key !== "audit" || userRole === "admin")).map(s=>(""")
sub("""      {section==="bookings"    && <MDBookings""",
    """      {section==="audit" && userRole==="admin" && <MDAudit members={members} visitors={visitors} showToast={showToast}/>}
      {section==="bookings"    && <MDBookings""")

# ── 4. The audit log screen ──────────────────────────────────────────────────
sub("""const MD_GROUPS = [""", r"""// ─── Audit log screen (admins only, read-only) ──────────────────────────────
const AUDIT_DATA = { "rota-members":"Members", "rota-rotas":"Rota days", "rota-specials":"Special occasions", "rota-config":"Settings",
  "rota-acts":"Activities", "rota-registers":"Registers", "rota-regentries":"Register entries", "rota-sheets":"Rota Reports",
  "rota-offers":"Requests & bookings", "rota-cash":"Cash in hand", "rota-sevas":"Services", "rota-sponsorships":"Sponsorships",
  "rota-inventory":"Inventory", "rota-itineraries":"Event Schedule", "rota-prasadham":"Prasadham", "rota-priests":"Priests",
  "rota-hundi":"Hundi", "rota-budgets":"Budgets", "rota-fbquestions":"Feedback forms", "rota-donors":"Donors",
  "rota-poster":"Poster", "rota-standingorders":"Standing orders", "rota-visitors":"Visitors" };
const AUDIT_KINDS = [["", "Everything"], ["signin", "Sign-ins & failed sign-ins"], ["data", "Saved changes"], ["screen", "Screens opened"],
  ["field", "Fields changed"], ["press", "Buttons pressed"], ["share", "Prints, shares & downloads"]];
const auditKind = r => r.area === "Sign-in" || /sign|pin/i.test(r.action) ? "signin" : r.action === "Saved" ? "data"
  : r.action === "Opened screen" ? "screen" : r.action === "Changed field" ? "field" : r.action === "Pressed" ? "press"
  : /print|whatsapp|download|email|link/i.test(r.action) ? "share" : "other";

function MDAudit({ members = [], visitors = [], showToast }) {
  const ymd = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  const ago = n => { const d = new Date(); d.setDate(d.getDate() - n); return ymd(d); };
  const [from, setFrom] = useState(ago(6)), [to, setTo] = useState(ago(0));
  const [items, setItems] = useState(null), [err, setErr] = useState(""), [busy, setBusy] = useState(false);
  const [q, setQ] = useState(""), [who, setWho] = useState(""), [kind, setKind] = useState(""), [area, setArea] = useState(""), [action, setAction] = useState("");
  const [shown, setShown] = useState(200), [open, setOpen] = useState({});

  // Member ids in saved changes read as names
  const idNames = React.useMemo(() => {
    const m = {}; [...members, ...visitors].forEach(x => { if (x && x.id && String(x.id).length >= 5 && x.name) m[x.id] = x.name; });
    const ids = Object.keys(m).map(k => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    return { m, re: ids.length ? new RegExp("\\b(" + ids.join("|") + ")\\b", "g") : null };
  }, [members, visitors]);
  const readable = t => idNames.re ? String(t || "").replace(idNames.re, id => idNames.m[id] || id) : String(t || "");

  const load = (f = from, t = to) => {
    if (!isConfigured() || !DB.token) { setErr("The audit log needs the online database."); return; }
    setBusy(true); setErr("");
    DB.rpc("rota_audit_list", { p_token: DB.token, p_from: f, p_to: t })
      .then(r => {
        if (r && r.error) { setErr(r.error === "session" ? "Session expired — please sign in again" : r.error); return; }
        setItems(((r && r.items) || []).map(x => ({ ...x,
          areaText: x.action === "Saved" ? "Data · " + (AUDIT_DATA[x.area] || x.area) : x.area,
          detailText: readable(x.detail), kind: auditKind(x) })));
        setShown(200); setOpen({});
      })
      .catch(e => setErr(/404|rota_audit_list/.test(e.message) ? "The audit log isn't set up yet — run supabase/audit-log.sql in Supabase." : e.message))
      .finally(() => setBusy(false));
  };
  useEffect(() => { load(); }, []);
  const quick = n => { const f = ago(n), t = ago(0); setFrom(f); setTo(t); load(f, t); };

  const all = items || [];
  const opts = k => [...new Set(all.map(x => x[k]).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const rows = all.filter(x => (!who || x.who === who) && (!kind || x.kind === kind) && (!area || x.areaText === area) && (!action || x.action === action)
    && words.every(w => (x.who + " " + x.role + " " + x.action + " " + x.areaText + " " + x.detailText + " " + fmtWhen(x.at)).toLowerCase().includes(w)));
  function fmtWhen(at) { const d = new Date(at); return d.toLocaleDateString("en-GB", { day:"2-digit", month:"short", year:"numeric" }) + " " + d.toLocaleTimeString("en-GB"); }
  const filtersOn = q || who || kind || area || action;

  const download = async () => {
    try {
      const X = await loadXLSX();
      const data = rows.map(x => { const d = new Date(x.at);
        return { "Date": d.toLocaleDateString("en-GB"), "Time": d.toLocaleTimeString("en-GB"), "Person": x.who, "Role": x.role,
          "Action": x.action, "Screen / data": x.areaText, "Details": x.detailText, "Recorded by": x.source === "app" ? "App" : "Database" }; });
      const ws = X.utils.json_to_sheet(data.length ? data : [{ "Date":"", "Time":"", "Person":"", "Role":"", "Action":"", "Screen / data":"", "Details":"No entries", "Recorded by":"" }]);
      ws["!cols"] = [{ wch:11 }, { wch:9 }, { wch:22 }, { wch:16 }, { wch:20 }, { wch:28 }, { wch:90 }, { wch:11 }];
      ws["!autofilter"] = { ref: ws["!ref"] };
      const wb = X.utils.book_new(); X.utils.book_append_sheet(wb, ws, "Audit log");
      const name = "Audit log " + from + " to " + to + ".xlsx";
      AUDIT.note("Downloaded", name + (filtersOn ? " (filtered: " + rows.length + " of " + all.length + ")" : ""));
      AUDIT.noted = true; X.writeFile(wb, name); AUDIT.noted = false;
    } catch (e) { showToast(e.message || "Couldn't make the spreadsheet", "error"); }
  };

  const sel = "border border-slate-300 rounded-lg px-2 py-1.5 text-sm bg-white min-w-0";
  const tone = { signin:"bg-sky-100 text-sky-800", data:"bg-emerald-100 text-emerald-800", screen:"bg-slate-100 text-slate-600",
    field:"bg-amber-100 text-amber-800", press:"bg-indigo-50 text-indigo-700", share:"bg-pink-100 text-pink-800", other:"bg-slate-100 text-slate-700" };
  return (
    <div className="space-y-4">
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm p-4 space-y-3">
        <div>
          <h3 className="font-bold text-slate-800">🛡 Audit log</h3>
          <p className="text-xs text-slate-500">Every sign-in and failed sign-in, screen opened, button pressed, field changed and saved change, for admins, Rota Leads, Secondary and volunteers. Entries can't be edited or deleted. PINs are never recorded.</p>
        </div>
        <div className="flex flex-wrap items-end gap-2">
          <label className="text-xs text-slate-500">From<input type="date" aria-label="Audit from" value={from} max={to} onChange={e => setFrom(e.target.value)} className={sel + " block"}/></label>
          <label className="text-xs text-slate-500">To<input type="date" aria-label="Audit to" value={to} min={from} onChange={e => setTo(e.target.value)} className={sel + " block"}/></label>
          <button onClick={() => load()} disabled={busy} className="bg-indigo-600 text-white text-sm font-semibold px-4 py-2 rounded-lg disabled:opacity-50">{busy ? "Loading…" : "Show"}</button>
          <div className="flex gap-1">
            {[[0, "Today"], [6, "7 days"], [29, "30 days"], [89, "90 days"]].map(([n, l]) =>
              <button key={l} onClick={() => quick(n)} className="text-xs border border-slate-300 rounded-lg px-2 py-1.5 hover:bg-slate-50">{l}</button>)}
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2">
          <input value={q} onChange={e => { setQ(e.target.value); setShown(200); }} aria-label="Search audit log" placeholder="🔍 Search name, screen, field, value…" className={sel + " lg:col-span-2"}/>
          <select value={who} onChange={e => setWho(e.target.value)} aria-label="Audit person" className={sel}><option value="">All people</option>{opts("who").map(v => <option key={v}>{v}</option>)}</select>
          <select value={kind} onChange={e => setKind(e.target.value)} aria-label="Audit type" className={sel}>{AUDIT_KINDS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select>
          <select value={area} onChange={e => setArea(e.target.value)} aria-label="Audit screen" className={sel}><option value="">All screens & data</option>{opts("areaText").map(v => <option key={v}>{v}</option>)}</select>
          <select value={action} onChange={e => setAction(e.target.value)} aria-label="Audit action" className={sel + " lg:col-start-3"}><option value="">All actions</option>{opts("action").map(v => <option key={v}>{v}</option>)}</select>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm text-slate-600">{items ? (filtersOn ? rows.length + " of " : "") + all.length + " entr" + (all.length === 1 ? "y" : "ies") : ""}</span>
          {filtersOn && <button onClick={() => { setQ(""); setWho(""); setKind(""); setArea(""); setAction(""); }} className="text-xs text-indigo-600 underline">Clear filters</button>}
          <button onClick={download} disabled={!items} className="ml-auto bg-emerald-600 text-white text-sm font-semibold px-4 py-2 rounded-lg disabled:opacity-50">⬇ Download Excel</button>
        </div>
        {err && <p className="text-sm text-red-600">{err}</p>}
      </div>

      {items && <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="hidden md:grid grid-cols-[9.5rem_10rem_9rem_11rem_1fr] gap-3 px-4 py-2 bg-slate-50 text-xs font-bold text-slate-500 uppercase tracking-wide">
          <span>When</span><span>Person</span><span>Action</span><span>Screen / data</span><span>Details</span>
        </div>
        {rows.length === 0 && <p className="px-4 py-6 text-sm text-slate-500 text-center">Nothing recorded{filtersOn ? " that matches" : " in these dates"}.</p>}
        {rows.slice(0, shown).map(x => { const long = x.detailText.length > 160, isOpen = open[x.id];
          return (
          <div key={x.id} className="md:grid grid-cols-[9.5rem_10rem_9rem_11rem_1fr] gap-3 px-4 py-2 border-t border-slate-100 text-sm">
            <span className="text-xs text-slate-500 tabular-nums">{fmtWhen(x.at)}</span>
            <span className="block"><span className="font-semibold text-slate-800">{x.who}</span>{x.role && <span className="block text-xs text-slate-500">{x.role}</span>}</span>
            <span><span className={"inline-block text-xs font-semibold px-2 py-0.5 rounded-full " + (x.action === "Failed sign-in" ? "bg-red-100 text-red-700" : tone[x.kind])}>{x.action}</span></span>
            <span className="block text-xs text-slate-600 break-words">{x.areaText}</span>
            <span className="block text-xs text-slate-700 break-words whitespace-pre-wrap">{long && !isOpen ? x.detailText.slice(0, 160) + "…" : x.detailText}
              {long && <button onClick={() => setOpen({ ...open, [x.id]: !isOpen })} className="ml-1 text-indigo-600 underline">{isOpen ? "less" : "more"}</button>}</span>
          </div>); })}
        {rows.length > shown && <button onClick={() => setShown(shown + 300)} className="w-full py-2 text-sm text-indigo-600 font-semibold border-t border-slate-100 hover:bg-slate-50">Show more ({rows.length - shown} left)</button>}
      </div>}
    </div>
  );
}

const MD_GROUPS = [""")

# ── 5. Release numbers (releases.json, stamped by build.sh) ──────────────────
sub("""const POWERED_BY = "Powered by Ramkey Solutions Ltd, U.K.";""",
    """const POWERED_BY = "Powered by Ramkey Solutions Ltd, U.K.";
// Release number from releases.json (build.sh); "local" when opened from the source file
const APP_RELEASE = (typeof window !== "undefined" && window.APP_RELEASE) || "";
const RELEASE_TEXT = APP_RELEASE ? "Release " + APP_RELEASE : "Release: local copy";""")
sub("""      <footer className="text-center text-[11px] text-slate-400 py-4">{POWERED_BY}</footer>""",
    """      <footer className="text-center text-[11px] text-slate-400 py-4">{POWERED_BY} · {RELEASE_TEXT}</footer>""")
sub("""      <div className="mt-6 text-center text-[11px] text-indigo-200/70">{POWERED_BY}</div>""",
    """      <div className="mt-6 text-center text-[11px] text-indigo-200/70">{POWERED_BY} · {RELEASE_TEXT}</div>""", 2)
sub("""        <div className="text-center text-[11px] text-slate-400 pt-4">{POWERED_BY}</div>""",
    """        <div className="text-center text-[11px] text-slate-400 pt-4">{POWERED_BY} · {RELEASE_TEXT}</div>""")
sub("""      <p className="text-center text-xs text-slate-400">App version {window.APP_BUILD || "local"}</p>""",
    """      <p className="text-center text-xs text-slate-400">{RELEASE_TEXT} · build {window.APP_BUILD || "local"}</p>""")
# Update pill names the new release
sub("""  const [fresh, setFresh] = useState(false);
  useEffect(() => {
    if (!window.APP_BUILD) return;""", """  const [fresh, setFresh] = useState(false);
  useEffect(() => {
    if (!window.APP_BUILD) return;""")
sub("""      .then(v => { if (v && v.build && v.build !== window.APP_BUILD) setFresh(true); })""",
    """      .then(v => { if (v && v.build && v.build !== window.APP_BUILD) setFresh(v.release ? "Release " + v.release : true); })""")
sub("""      New version available
""", """      {typeof fresh === "string" ? fresh + " available" : "New version available"}
""")
# The audit log notes which release each person signs in with
sub("""  useEffect(() => { if (userRole && subTab !== "Master Data") AUDIT.setScreen(topTab + " › " + subTab); }, [userRole, topTab, subTab]);""",
    """  useEffect(() => { if (userRole && subTab !== "Master Data") AUDIT.setScreen(topTab + " › " + subTab); }, [userRole, topTab, subTab]);
  const auditStarted = useRef(false);
  useEffect(() => { if (!userRole || auditStarted.current) return; auditStarted.current = true;
    const ua = navigator.userAgent, dev = /iPhone|iPad/.test(ua) ? "iPhone/iPad" : /Android/.test(ua) ? "Android" : /Mac/.test(ua) ? "Mac" : /Windows/.test(ua) ? "Windows" : "Other";
    const br = /Edg\\//.test(ua) ? "Edge" : /CriOS|Chrome\\//.test(ua) ? "Chrome" : /FxiOS|Firefox\\//.test(ua) ? "Firefox" : /Safari\\//.test(ua) ? "Safari" : "browser";
    AUDIT.note("App started", RELEASE_TEXT + " (build " + (window.APP_BUILD || "local") + ") · " + dev + " · " + br, "Sign-in"); }, [userRole]);""")
# Release history on the audit screen
sub("""        {err && <p className="text-sm text-red-600">{err}</p>}
      </div>
""", """        {err && <p className="text-sm text-red-600">{err}</p>}
      </div>

      <details className="bg-white border border-slate-200 rounded-2xl shadow-sm px-4 py-3">
        <summary className="font-semibold text-slate-700 cursor-pointer text-sm">📦 Releases · this app is {RELEASE_TEXT}</summary>
        <div className="mt-2 divide-y divide-slate-100">
          {(window.APP_RELEASES || []).map(r => (
            <div key={r.release} className="py-2 text-sm flex gap-3">
              <span className="font-bold text-indigo-700 w-12 flex-shrink-0">{r.release}</span>
              <span className="text-xs text-slate-500 w-24 flex-shrink-0">{new Date(r.date + "T12:00:00").toLocaleDateString("en-GB", { day:"numeric", month:"short", year:"numeric" })}</span>
              <span className="text-slate-700">{r.notes}</span>
            </div>))}
          {!(window.APP_RELEASES || []).length && <p className="text-xs text-slate-500 py-2">Release history shows in the published app.</p>}
        </div>
      </details>
""")

P.write_text(s)
print("audit log patch applied")
