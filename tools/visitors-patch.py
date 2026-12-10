p = "Index.html"; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

# ───────────────────────── components (before VolunteerServices) ─────────────────────────
COMP = r'''// ─── Visitors (QR code) ─────────────────────────────────────────────────────
// A newcomer scans the temple's QR code (Settings) and opens the app with "?visit".
// No sign-in: they can register as a visitor (name, WhatsApp group, weekly email,
// "I'd like to volunteer") or skip as a guest, then see the temple pages.
// Server: supabase/visitors.sql. App data "rota-visitors" (admins only) =
//   [{ id, name, phone, whatsapp, email, weeklyEmail, joinedAt, updatedAt, via:"qr",
//      volunteer: ""|"pending"|"accepted"|"declined", volunteerAskedAt, volunteerDecidedAt, addedToGroup }]
const VISITOR_KEY = "rota-visitor";   // this phone's own visitor record
const QR_LIB = "https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js";
const visitorUrl = () => window.location.origin + window.location.pathname + "?visit";
const isVisitLink = () => /[?&]visit(=|&|$)/.test(window.location.search);
const SIGNUP_PREFILL = {};
const waLink = phone => { let d = String(phone || "").replace(/\D/g, ""); if (d.startsWith("00")) d = d.slice(2); else if (d.startsWith("0")) d = "44" + d.slice(1); return d.length >= 10 ? "https://wa.me/" + d : ""; };
const shortDate = d => d ? new Date(d).toLocaleDateString("en-GB", { day:"numeric", month:"short", year:"numeric" }) : "";

function VisitorJoinForm({ me, orgName, onSaved, onSkip, onCancel, askVolunteer = false }) {
  const volDone = me.volunteer === "pending" || me.volunteer === "accepted";
  const [f, setF] = useState({ name: me.name || "", phone: me.phone || "", email: me.email || "",
    whatsapp: me.registered ? !!me.whatsapp : true, weeklyEmail: me.registered ? !!me.weeklyEmail : true, volunteer: askVolunteer });
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const send = async () => {
    setErr("");
    if (!f.name.trim()) return setErr("Please enter your name");
    if (!f.whatsapp && !f.weeklyEmail && !f.volunteer) return setErr("Please tick at least one option");
    if ((f.whatsapp || f.volunteer) && f.phone.replace(/\D/g, "").length < 10) return setErr("Please enter your mobile number");
    if ((f.weeklyEmail || f.email.trim()) && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.trim())) return setErr("Please enter a valid email address");
    setBusy(true);
    try {
      const v = { name: f.name.trim(), phone: f.phone.trim(), email: f.email.trim(), whatsapp: f.whatsapp, weeklyEmail: f.weeklyEmail };
      let id = me.id || "", vol = me.volunteer || "";
      if (isConfigured()) {
        const res = await DB.rpc("rota_visitor_join", { p: { id, ...v, volunteer: f.volunteer } });
        if (!res || !res.ok) { setBusy(false); return setErr((res && res.error) || "Couldn't send — please try again"); }
        id = res.id; vol = res.volunteer || vol;
      } else { id = id || uid(); if (f.volunteer && !vol) vol = "pending"; }
      onSaved({ ...me, ...v, id, volunteer: vol, registered: true, guest: false });
    } catch (e) {
      setErr(/404|rota_visitor/.test(e.message || "") ? "This isn't switched on yet — please ask the temple." : "Couldn't reach the server — check the connection");
    }
    setBusy(false);
  };
  const ic = "w-full border border-slate-200 rounded-lg px-3 py-2 text-base sm:text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const tick = (k, label, sub) => (
    <label className={"flex items-start gap-3 rounded-xl border px-3 py-2.5 cursor-pointer " + (f[k] ? "border-indigo-300 bg-indigo-50" : "border-slate-200 bg-white")}>
      <input type="checkbox" checked={f[k]} onChange={e => setF({ ...f, [k]: e.target.checked })} className="mt-1 w-4 h-4 accent-indigo-600"/>
      <span className="text-sm"><span className="font-semibold text-slate-800">{label}</span>{sub && <span className="block text-xs text-slate-500">{sub}</span>}</span>
    </label>);
  return (
    <div className="space-y-3">
      <label className="block text-xs font-semibold text-slate-600">Your name *<input value={f.name} onChange={e => setF({ ...f, name: e.target.value })} autoComplete="name" className={ic}/></label>
      <label className="block text-xs font-semibold text-slate-600">Mobile number (WhatsApp)<input type="tel" value={f.phone} onChange={e => setF({ ...f, phone: e.target.value })} autoComplete="tel" placeholder="07…" className={ic}/></label>
      <label className="block text-xs font-semibold text-slate-600">Email<input type="email" value={f.email} onChange={e => setF({ ...f, email: e.target.value })} autoComplete="email" className={ic}/></label>
      <div className="space-y-2">
        {tick("whatsapp", "💬 Add me to the temple WhatsApp group", "News, festival days and pooja timings")}
        {tick("weeklyEmail", "📧 Send me the weekly email")}
        {!volDone && tick("volunteer", "🙋 I'd like to volunteer at the temple", "The temple will get in touch, then you can register as a volunteer")}
      </div>
      <p className="text-[11px] text-slate-500 leading-snug">By registering you agree that {orgName || "the temple"} may use these details to add you to the WhatsApp group and send you the weekly email. Ask us any time to be removed.</p>
      {err && <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
      <button onClick={send} disabled={busy} className="w-full bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl py-3 text-sm font-bold disabled:opacity-60">
        {busy ? "Sending…" : me.registered ? "Save my details" : "Register as a visitor"}</button>
      {onSkip && <button onClick={onSkip} className="w-full bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl py-3 text-sm font-semibold">Skip — continue as a guest</button>}
      {onCancel && <button onClick={onCancel} className="w-full text-sm text-slate-500 py-1">Cancel</button>}
    </div>
  );
}

function VisitorApp({ baseConfig = {}, onSignIn, onRegister }) {
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const [me, setMeS] = useState(() => LS.get(VISITOR_KEY, {}));
  const meRef = useRef(me); meRef.current = me;
  const setMe = m => { meRef.current = m; setMeS(m); LS.set(VISITOR_KEY, m); };
  const [tab, setTab] = useState(() => { const m = LS.get(VISITOR_KEY, {}); return m.registered || m.guest ? "Home" : "Welcome"; });
  const [edit, setEdit] = useState("");   // "" | "details" | "volunteer"
  const [toast, setToast] = useState(null);
  const tRef = useRef(null);
  const showToast = (msg, type = "success") => { clearTimeout(tRef.current); setToast({ msg, type }); tRef.current = setTimeout(() => setToast(null), 3200); };
  const load = async () => {
    setErr("");
    if (!isConfigured()) {
      setData({ config: baseConfig, sevas: LS.get("rota-sevas", []), specials: LS.get("rota-specials", []),
                itineraries: LS.get("rota-itineraries", []).filter(i => i.published), fb: LS.get("rota-fbquestions", FB_BLANK) });
      return;
    }
    try {
      const r = await DB.rpc("rota_visitor_view");
      if (!r || !r["rota-config"]) throw new Error("rota_visitor_view");
      setData({ config: { ...DEFAULT_CONFIG, ...r["rota-config"] }, sevas: r["rota-sevas"] || [], specials: r["rota-specials"] || [],
                itineraries: r["rota-itineraries"] || [], fb: r["rota-fbquestions"] || FB_BLANK });
    } catch (e) {
      setErr(/404|rota_visitor/.test(e.message || "") ? "Visitor pages aren't switched on yet — please ask the temple admin." : "Couldn't reach the server — check the connection and try again.");
    }
  };
  useEffect(() => { load(); }, []);
  // Has the temple answered their request to volunteer?
  useEffect(() => {
    if (!isConfigured() || !me.id || me.volunteer !== "pending") return;
    DB.rpc("rota_visitor_status", { p_id: me.id }).then(r => {
      if (r && r.found && r.volunteer && r.volunteer !== meRef.current.volunteer) setMe({ ...meRef.current, volunteer: r.volunteer });
    }).catch(() => {});
  }, [me.id]);

  const cfg = (data && data.config) || baseConfig;
  const org = cfg.fullName || cfg.orgName || "the temple";
  const saved = m => { const first = !meRef.current.registered; setMe(m); setEdit(""); setTab("Home"); window.scrollTo(0, 0);
    showToast(first ? "Thank you, " + m.name.split(" ")[0] + " 🙏 You're registered" : "Your details are saved"); };
  // Book Pooja: each new booking goes to the temple; this phone keeps a copy to show its status
  const book = list => {
    const old = new Set((meRef.current.bookings || []).map(o => o.id));
    list.filter(o => !old.has(o.id)).forEach(async b => {
      const keep = id => { const cur = meRef.current; setMe({ ...cur, bookings: [...(cur.bookings || []), { ...b, id }].slice(-20) }); };
      if (!isConfigured()) return keep(b.id);
      try {
        const r = await DB.rpc("rota_visitor_book", { p: { ...b, visitorId: meRef.current.id || "" } });
        if (r && r.ok) keep(r.id); else showToast((r && r.error) || "Couldn't send the booking", "error");
      } catch (e) { showToast("Couldn't reach the server — the booking wasn't sent", "error"); }
    });
  };
  const TABS = [["Home", "🏠"], ["Temple Schedule", "🕉️"], ["Services", "🙏"], ["Book Pooja", "🪔"], ["Feedback", "⭐"]];

  const header = (
    <header className="bg-gradient-to-r from-indigo-700 to-violet-700 text-white">
      <div className="max-w-3xl mx-auto px-4 py-3 flex items-center gap-3">
        {cfg.logo ? <OrgLogo config={cfg} size="w-10 h-10"/> : <span className="text-2xl">🕉️</span>}
        <div className="flex-1 min-w-0">
          <div className="font-bold truncate">{cfg.orgName || "Temple"}</div>
          <div className="text-[11px] text-indigo-200 truncate">{me.registered ? "🙏 Welcome, " + (me.name || "").split(" ")[0] : "🙏 Welcome, guest"}</div>
        </div>
        <button onClick={onSignIn} className="text-[11px] bg-white/10 hover:bg-white/20 border border-white/20 rounded-lg px-2.5 py-1.5 font-semibold whitespace-nowrap">Member sign in</button>
      </div>
    </header>);

  if (err || !data) return (
    <div className="min-h-screen bg-slate-50">{header}
      <div className="max-w-md mx-auto p-6 text-center text-sm text-slate-500">
        {err ? <><div className="text-red-600 mb-3">{err}</div><button onClick={load} className="bg-indigo-600 text-white rounded-lg px-4 py-2 font-semibold">Try again</button></> : "Loading…"}
      </div>
    </div>);

  if (tab === "Welcome") return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-indigo-800 to-violet-900 flex flex-col items-center justify-center p-4">
      <div className="text-center mb-5">
        {cfg.logo ? <div className="flex justify-center mb-3"><OrgLogo config={cfg} size="w-20 h-20"/></div> : <div className="text-5xl mb-2">🕉️</div>}
        <h1 className="text-2xl font-black text-white">{cfg.orgName}</h1>
        {cfg.location && <p className="text-indigo-300 mt-1 text-xs">📍 {cfg.location}{cfg.day ? " · " + cfg.day + "s" : ""}{cfg.startTime ? " · " + cfg.startTime : ""}</p>}
      </div>
      <div className="bg-white rounded-2xl shadow-2xl p-6 w-full max-w-md space-y-3">
        <h2 className="text-xl font-bold text-slate-800 text-center">Welcome 🙏</h2>
        <p className="text-sm text-slate-500 text-center">Register as a visitor to join our WhatsApp group and weekly email — or skip and look around as a guest.</p>
        <VisitorJoinForm me={me} orgName={org} onSaved={saved} onSkip={() => { setMe({ ...me, guest: true }); setTab("Home"); }}/>
      </div>
      <div className="mt-6 text-center text-[11px] text-indigo-200/70">{POWERED_BY}</div>
    </div>);

  const contact = orgContact(cfg);
  return (
    <div className="min-h-screen bg-slate-50 pb-24 md:pb-6">
      {header}
      <nav className="bg-white border-b border-slate-200 sticky top-0 z-30">
        <div className="max-w-3xl mx-auto px-2 py-2 flex gap-1.5 overflow-x-auto">
          {TABS.map(([t, ic]) => (
            <button key={t} onClick={() => { setTab(t); window.scrollTo(0, 0); }}
              className={"flex-shrink-0 px-3 py-2 rounded-xl text-xs font-semibold whitespace-nowrap " + (tab === t ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-600")}>{ic} {t}</button>))}
        </div>
      </nav>
      <main className="max-w-3xl mx-auto p-4 space-y-4">
        {tab === "Home" && <>
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 flex gap-4 items-start">
            {cfg.logo && <OrgLogo config={cfg} size="w-16 h-16"/>}
            <div className="min-w-0 space-y-1 text-sm text-slate-600">
              <h2 className="text-lg font-bold text-slate-800 leading-snug">{org}</h2>
              {cfg.location && <div>📍 {cfg.location}</div>}
              {cfg.day && <div>🕉️ Every {cfg.day}{cfg.startTime ? " from " + cfg.startTime : ""}</div>}
              {contact && <div>📞 {contact}</div>}
              {cfg.charityNo && <div className="text-xs text-slate-400">Registered charity {cfg.charityNo}</div>}
            </div>
          </div>
          {edit ? (
            <div className="bg-white rounded-2xl border border-indigo-200 shadow-sm p-5 space-y-3">
              <h3 className="font-bold text-slate-800">{edit === "volunteer" ? "🙋 Volunteer with us" : me.registered ? "My details" : "Register as a visitor"}</h3>
              <VisitorJoinForm me={me} orgName={org} onSaved={saved} onCancel={() => setEdit("")} askVolunteer={edit === "volunteer"}/>
            </div>
          ) : me.registered ? (
            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-5 space-y-2 text-sm">
              <div className="font-bold text-emerald-800">✅ You're registered as a visitor</div>
              {me.whatsapp && <div className="text-emerald-700">💬 WhatsApp group: {me.phone}</div>}
              {me.weeklyEmail && <div className="text-emerald-700">📧 Weekly email: {me.email}</div>}
              <button onClick={() => setEdit("details")} className="text-xs text-emerald-700 underline font-semibold">Change my details</button>
            </div>
          ) : (
            <div className="bg-indigo-50 border border-indigo-200 rounded-2xl p-5 space-y-2 text-sm">
              <div className="font-bold text-indigo-800">Stay in touch</div>
              <p className="text-indigo-700">Join our WhatsApp group and weekly email.</p>
              <button onClick={() => setEdit("details")} className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm font-bold">Register as a visitor</button>
            </div>
          )}
          {!edit && (me.volunteer === "accepted" ? (
            <div className="bg-emerald-600 text-white rounded-2xl p-5 space-y-2">
              <div className="font-bold">🎉 You've been accepted as a volunteer!</div>
              <p className="text-sm text-emerald-50">Register now to join the volunteer team. The admin will then give you access.</p>
              <button onClick={() => onRegister(me)} className="bg-white text-emerald-700 rounded-lg px-4 py-2 text-sm font-bold">Register as a volunteer →</button>
            </div>
          ) : me.volunteer === "pending" ? (
            <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 text-sm text-amber-800">🙋 Thank you for offering to volunteer. Your request is with the temple — we'll be in touch.</div>
          ) : me.volunteer === "declined" ? (
            <div className="bg-slate-100 border border-slate-200 rounded-2xl p-4 text-sm text-slate-600">🙏 Thank you for offering to volunteer. The temple isn't adding volunteers just now.</div>
          ) : (
            <button onClick={() => setEdit("volunteer")} className="w-full bg-white border border-slate-200 rounded-2xl p-4 text-left text-sm shadow-sm hover:bg-slate-50">
              <span className="font-bold text-slate-800">🙋 Would you like to volunteer?</span>
              <span className="block text-xs text-slate-500 mt-0.5">Let the temple know — once accepted you can register and join the volunteer team.</span>
            </button>
          ))}
          <div className="grid grid-cols-2 gap-2">
            {TABS.slice(1).map(([t, ic]) => (
              <button key={t} onClick={() => { setTab(t); window.scrollTo(0, 0); }} className="bg-white border border-slate-200 rounded-2xl p-4 text-left shadow-sm hover:bg-slate-50">
                <div className="text-2xl">{ic}</div><div className="font-semibold text-sm text-slate-800 mt-1">{t}</div></button>))}
          </div>
        </>}
        {tab === "Temple Schedule" && <VolunteerItinerary itineraries={data.itineraries}/>}
        {tab === "Services"        && <VolunteerServices sevas={data.sevas} onBook={id => { BOOK_START.serviceId = id; setTab("Book Pooja"); window.scrollTo(0, 0); }}/>}
        {tab === "Book Pooja"      && <BookPooja sevas={data.sevas} members={[{ id:"visitor", name: me.name || "", phone: me.phone || "", email: me.email || "" }]}
                                        generalOffers={me.bookings || []} upGeneralOffers={book} currentUser={{ memberId:"visitor", name: me.name || "", visitor: true }}
                                        config={cfg} showToast={showToast} specials={data.specials} itineraries={data.itineraries}/>}
        {tab === "Feedback"        && <VolunteerFeedback fb={data.fb} specials={data.specials} itineraries={data.itineraries} showToast={showToast}
                                        visitor={{ name: me.registered ? me.name : "", given: me.given || [] }} onGiven={g => setMe({ ...meRef.current, given: g })}/>}
        <div className="text-center text-[11px] text-slate-400 pt-4">{POWERED_BY}</div>
      </main>
      {toast && <Toast {...toast}/>}
    </div>
  );
}

// ── Settings: the visitor QR code, to print or share ─────────────────────────
function VisitorQR({ config = {} }) {
  const url = visitorUrl();
  const [svg, setSvg] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => {
    loadScriptOnce(QR_LIB, () => window.qrcode).then(() => {
      const q = window.qrcode(0, "M"); q.addData(url); q.make();
      setSvg(q.createSvgTag({ cellSize: 6, margin: 2, scalable: true }));
    }).catch(() => setErr("Couldn't load the QR code maker — check the connection"));
  }, [url]);
  const org = config.fullName || config.orgName || "";
  const posterHtml = () => {
    const e = s => String(s || "").replace(/[&<>"]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;" }[c]));
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><title>" + e(config.orgName) + " — Scan to visit</title><style>"
      + "@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;color:#1e1b4b}"
      + ".page{width:210mm;height:296mm;padding:16mm 18mm;display:flex;flex-direction:column;align-items:center;text-align:center}"
      + ".logo{height:30mm;margin-bottom:5mm}h1{font-size:26px;margin:0 0 2mm}.loc{color:#475569;font-size:14px;margin-bottom:8mm}"
      + "h2{font-size:34px;color:#4338ca;margin:0 0 3mm}.sub{font-size:16px;color:#334155;margin-bottom:6mm}"
      + ".qr{width:105mm;height:105mm;padding:3mm;border:2mm solid #4338ca;border-radius:6mm}.qr svg{width:100%;height:100%}"
      + "ul{list-style:none;padding:0;margin:8mm 0 0;font-size:16px;line-height:1.9;text-align:left}"
      + ".url{margin-top:auto;font-size:12px;color:#64748b}.pw{font-size:10px;color:#94a3b8;margin-top:2mm}"
      + "@media screen{body{background:#e2e8f0}.page{background:#fff;margin:10mm auto;box-shadow:0 2px 8px #0003}}@media print{.noprint{display:none}}</style></head><body><div class='page'>"
      + (config.logo ? "<img class='logo' src='" + config.logo + "'/>" : "")
      + "<h1>" + e(org) + "</h1>"
      + "<div class='loc'>" + e([config.location, config.day ? "Every " + config.day + (config.startTime ? " from " + config.startTime : "") : ""].filter(Boolean).join(" · ")) + "</div>"
      + "<h2>Welcome 🙏 Scan me</h2><div class='sub'>with your phone camera</div>"
      + "<div class='qr'>" + svg + "</div>"
      + "<ul><li>🕉️ Temple schedule and festival days</li><li>🙏 Our services</li><li>🪔 Book a pooja</li><li>💬 Join our WhatsApp group and weekly email</li><li>🙋 Volunteer with us</li></ul>"
      + "<div class='url'>" + e(url) + (config.charityNo ? " · Registered charity " + e(config.charityNo) : "") + "</div>"
      + "<div class='pw'>" + e(POWERED_BY) + "</div></div>"
      + "<button class='noprint' onclick='window.print()' style='position:fixed;bottom:16px;right:16px;background:#3730a3;color:#fff;border:0;padding:8px 20px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer'>Print / Save as PDF</button>"
      + "<script>window.onload=function(){setTimeout(function(){window.print();},400);};<\/script></body></html>";
  };
  const print = () => { const w = window.open("", "_blank"); if (!w) return; w.document.write(posterHtml()); w.document.close(); };
  const png = () => {
    const img = new Image();
    img.onload = () => { const c = document.createElement("canvas"); c.width = c.height = 1024; const g = c.getContext("2d");
      g.fillStyle = "#fff"; g.fillRect(0, 0, 1024, 1024); g.drawImage(img, 0, 0, 1024, 1024);
      const a = document.createElement("a"); a.href = c.toDataURL("image/png"); a.download = (config.orgName || "temple").replace(/[^\w]+/g, "-") + "-visitor-qr.png"; a.click(); };
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg.replace("<svg ", "<svg width='1024' height='1024' "));
  };
  const [copied, setCopied] = useState(false);
  const copy = () => { try { navigator.clipboard.writeText(url); setCopied(true); setTimeout(() => setCopied(false), 2000); } catch (e) {} };
  const share = () => { try { navigator.share({ title: config.orgName || "Temple", text: "Welcome to " + (org || "our temple") + " 🙏", url }); } catch (e) {} };
  const b = "text-xs font-bold px-3 py-2 rounded-lg ";
  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-3">
      <div>
        <h3 className="font-bold text-slate-800">📱 Visitor QR code</h3>
        <p className="text-xs text-slate-500 mt-0.5">Newcomers scan it to see the temple schedule and services, book a pooja and give feedback — no sign-in. They can register as a visitor for the WhatsApp group and weekly email, or ask to volunteer. You'll find them in Master Data → Members → Visitors.</p>
      </div>
      <div className="flex flex-col sm:flex-row gap-4 items-center">
        <div className="w-44 h-44 border border-slate-200 rounded-xl p-1 flex items-center justify-center bg-white [&>svg]:w-full [&>svg]:h-full" dangerouslySetInnerHTML={{ __html: svg || "" }}/>
        <div className="space-y-2 min-w-0 flex-1 w-full">
          {err && <div className="text-xs text-red-600">{err}</div>}
          <div className="text-xs text-slate-500 break-all">Opens: <b className="text-slate-700">{url}</b></div>
          <div className="flex flex-wrap gap-2">
            <button onClick={print} disabled={!svg} className={b + "bg-indigo-600 text-white disabled:opacity-40"}>🖨 Print poster (A4)</button>
            <button onClick={png} disabled={!svg} className={b + "bg-slate-100 text-slate-700 disabled:opacity-40"}>⬇ Download QR</button>
            <button onClick={copy} className={b + "bg-slate-100 text-slate-700"}>{copied ? "✓ Copied" : "🔗 Copy link"}</button>
            {navigator.share && <button onClick={share} className={b + "bg-slate-100 text-slate-700"}>📤 Share</button>}
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Admin: Master Data → Members → Visitors ─────────────────────────────────
function MDVisitors({ visitors = [], upVisitors, members = [], showToast }) {
  const [open, setOpen] = useState(false);
  const [filter, setFilter] = useState("all");
  const [del, setDel] = useState(null);
  const list = visitors.slice().sort((a, b) => String(b.joinedAt || "").localeCompare(String(a.joinedAt || "")));
  const toAdd = list.filter(v => v.whatsapp && !v.addedToGroup);
  const emails = list.filter(v => v.weeklyEmail && v.email);
  const vols = list.filter(v => v.volunteer);
  const shown = filter === "whatsapp" ? list.filter(v => v.whatsapp) : filter === "email" ? emails : filter === "volunteer" ? vols : list;
  const put = (id, ch) => upVisitors(visitors.map(v => v.id === id ? { ...v, ...ch } : v));
  const copy = (txt, what) => { try { navigator.clipboard.writeText(txt); showToast(what + " copied"); } catch (e) { showToast("Couldn't copy", "error"); } };
  const isMember = v => members.some(m => (v.email && m.email && m.email.toLowerCase() === v.email.toLowerCase()) || (v.phone && m.phone && m.phone.replace(/\D/g, "") === v.phone.replace(/\D/g, "")));
  const VOL = { pending:["🙋 Wants to volunteer","bg-amber-100 text-amber-700"], accepted:["✅ Volunteer accepted","bg-emerald-100 text-emerald-700"], declined:["Volunteer: declined","bg-slate-100 text-slate-500"] };
  return (
    <div className="space-y-3">
      <button onClick={() => setOpen(!open)} className="w-full bg-white rounded-2xl border border-slate-200 shadow-sm p-4 flex flex-wrap items-center gap-2 md:gap-3 text-left">
        <h2 className="font-bold text-slate-800 text-base flex-1 whitespace-nowrap">🙋 Visitors</h2>
        <span className="text-xs bg-slate-100 text-slate-700 px-2 py-1 rounded-lg font-semibold whitespace-nowrap">{list.length} registered</span>
        <span className="text-xs bg-emerald-50 text-emerald-700 px-2 py-1 rounded-lg font-semibold whitespace-nowrap">💬 {list.filter(v => v.whatsapp).length} WhatsApp</span>
        <span className="text-xs bg-sky-50 text-sky-700 px-2 py-1 rounded-lg font-semibold whitespace-nowrap">📧 {emails.length} email</span>
        {vols.length > 0 && <span className="text-xs bg-amber-50 text-amber-700 px-2 py-1 rounded-lg font-semibold whitespace-nowrap">🙋 {vols.length} volunteer</span>}
        <span className={"ml-auto text-xs font-bold px-3 py-1.5 rounded-lg whitespace-nowrap " + (open ? "bg-slate-100 text-slate-600" : "bg-indigo-600 text-white")}>{open ? "Hide ▲" : "Show ▼"}</span>
      </button>
      {open && <>
        <div className="flex flex-wrap gap-2 items-center">
          <div className="flex flex-wrap bg-slate-100 rounded-lg p-0.5 gap-0.5">
            {[["all","All"],["whatsapp","💬 WhatsApp"],["email","📧 Weekly email"],["volunteer","🙋 Volunteer"]].map(([k, l]) => (
              <button key={k} onClick={() => setFilter(k)} className={"px-3 py-1.5 rounded-md text-xs font-semibold " + (filter === k ? "bg-white text-slate-700 shadow-sm" : "text-slate-500")}>{l}</button>))}
          </div>
          <button onClick={() => copy(toAdd.map(v => v.name + " " + v.phone).join("\n"), toAdd.length + " WhatsApp numbers")} disabled={!toAdd.length}
            className="text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-lg font-bold disabled:opacity-40">Copy {toAdd.length} to add to WhatsApp</button>
          <button onClick={() => copy(emails.map(v => v.email).join(", "), emails.length + " emails")} disabled={!emails.length}
            className="text-xs bg-sky-600 text-white px-3 py-1.5 rounded-lg font-bold disabled:opacity-40">Copy {emails.length} emails</button>
        </div>
        {shown.length === 0 ? (
          <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center text-slate-400 text-sm">No visitors yet. Print the QR code from Settings and put it up at the temple.</div>
        ) : (
          <div className="space-y-2">
            {shown.map(v => (
              <div key={v.id} className="bg-white border border-slate-200 rounded-2xl px-4 py-3 shadow-sm text-sm space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <Avatar name={v.name}/>
                  <div className="flex-1 min-w-0">
                    <div className="font-semibold text-slate-800">{v.name}</div>
                    <div className="text-xs text-slate-400">Joined {shortDate(v.joinedAt)}</div>
                  </div>
                  {v.volunteer && <span className={"text-xs font-semibold px-2 py-0.5 rounded-full " + VOL[v.volunteer][1]}>{VOL[v.volunteer][0]}</span>}
                  {isMember(v) && <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-indigo-100 text-indigo-700">Registered member</span>}
                </div>
                <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-600">
                  {v.phone && <span>📱 {v.phone}{waLink(v.phone) && <a href={waLink(v.phone)} target="_blank" rel="noopener" className="ml-1 text-emerald-700 underline">WhatsApp</a>}</span>}
                  {v.email && <span>✉️ {v.email}</span>}
                  <span>{v.whatsapp ? "💬 Wants WhatsApp group" : "💬 No WhatsApp"}</span>
                  <span>{v.weeklyEmail ? "📧 Wants weekly email" : "📧 No email"}</span>
                </div>
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  {v.whatsapp && <button onClick={() => put(v.id, { addedToGroup: !v.addedToGroup })}
                    className={"text-xs px-2.5 py-1 rounded-lg font-semibold border " + (v.addedToGroup ? "bg-emerald-50 border-emerald-200 text-emerald-700" : "bg-white border-slate-200 text-slate-600")}>
                    {v.addedToGroup ? "✓ Added to WhatsApp group" : "Mark added to WhatsApp group"}</button>}
                  {del === v.id
                    ? <span className="text-xs">Remove {v.name}? <button onClick={() => { upVisitors(visitors.filter(x => x.id !== v.id)); setDel(null); showToast("Visitor removed"); }} className="text-red-600 font-bold underline">Remove</button> <button onClick={() => setDel(null)} className="text-slate-500">Cancel</button></span>
                    : <button onClick={() => setDel(v.id)} className="text-xs text-red-500 underline ml-auto">Remove</button>}
                </div>
              </div>
            ))}
          </div>
        )}
      </>}
    </div>
  );
}

// ── Admin: Requests → people who want to volunteer ──────────────────────────
function VisitorVolunteerRequests({ visitors = [], upVisitors, members = [], currentUser, showToast }) {
  const isMember = v => members.some(m => (v.email && m.email && m.email.toLowerCase() === v.email.toLowerCase()) || (v.phone && m.phone && m.phone.replace(/\D/g, "") === v.phone.replace(/\D/g, "")));
  const pending = visitors.filter(v => v.volunteer === "pending");
  const waiting = visitors.filter(v => v.volunteer === "accepted" && !isMember(v));
  if (!pending.length && !waiting.length) return null;
  const decide = (v, status) => { upVisitors(visitors.map(x => x.id === v.id ? { ...x, volunteer: status, volunteerDecidedAt: new Date().toISOString(), volunteerDecidedBy: (currentUser && currentUser.name) || "" } : x));
    showToast(status === "accepted" ? v.name + " accepted — they'll see a Register button in the app" : "Request declined"); };
  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      <div className="px-5 py-3 border-b border-slate-100 bg-amber-50 flex items-center gap-2">
        <span className="font-bold text-amber-800 text-sm flex-1">🙋 Visitors who want to volunteer</span>
        {pending.length > 0 && <span className="bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-full">{pending.length}</span>}
      </div>
      <div className="divide-y divide-slate-100">
        {pending.map(v => (
          <div key={v.id} className="px-5 py-3 text-sm flex flex-wrap items-center gap-2">
            <div className="flex-1 min-w-[12rem]">
              <div className="font-semibold text-slate-800">{v.name}</div>
              <div className="text-xs text-slate-500">{[v.phone, v.email].filter(Boolean).join(" · ")} · asked {shortDate(v.volunteerAskedAt || v.joinedAt)}
                {waLink(v.phone) && <a href={waLink(v.phone)} target="_blank" rel="noopener" className="ml-2 text-emerald-700 underline">WhatsApp</a>}</div>
            </div>
            <button onClick={() => decide(v, "accepted")} className="text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-lg font-bold">✓ Accept</button>
            <button onClick={() => decide(v, "declined")} className="text-xs text-red-500 underline">Decline</button>
          </div>
        ))}
        {waiting.length > 0 && (
          <div className="px-5 py-2.5 text-xs text-slate-500 bg-slate-50">
            Accepted, waiting for them to register: {waiting.map(v => v.name).join(", ")}. They register from the app (the QR code) — then approve them under Registration Requests.
          </div>
        )}
      </div>
    </div>
  );
}

function VolunteerServices('''
sub("function VolunteerServices(", COMP)

# ───────────────────────── BookPooja: no Cancel for visitors ─────────────────────────
L = s.index("function BookPooja(")
seg_old = '{o.status === "pending" && <button onClick={()=>cancel(o.id)} className="text-xs text-slate-400 underline">Cancel</button>}'
i = s.index(seg_old, L)
s = s[:i] + '{o.status === "pending" && !currentUser.visitor && <button onClick={()=>cancel(o.id)} className="text-xs text-slate-400 underline">Cancel</button>}' + s[i+len(seg_old):]

# ───────────────────────── Feedback for visitors ─────────────────────────
sub("function VolunteerFeedback({ fb = FB_BLANK, specials = [], itineraries = [], showToast }) {",
    "function VolunteerFeedback({ fb = FB_BLANK, specials = [], itineraries = [], showToast, visitor = null, onGiven }) {")
sub("""  useEffect(() => {
    if (!isConfigured() || !DB.token) return;
    DB.rpc("rota_feedback_mine\"""".replace('\\"', '"'), """  useEffect(() => {
    if (visitor) { setGiven(visitor.given || []); return; }
    if (!isConfigured() || !DB.token) return;
    DB.rpc("rota_feedback_mine\"""".replace('\\"', '"'))
sub("""      const res = await DB.rpc("rota_feedback_submit", { p_token: DB.token, p_entry: {
        formId: form.id, day, occasion: d.occasion || "", anonymous: anon, comment,
        answers: qs.map(q => ({ qid: q.id, score: scores[q.id], note: notes[q.id] || "" })) } });""",
"""      const entry = { formId: form.id, day, occasion: d.occasion || "", anonymous: anon, comment,
        answers: qs.map(q => ({ qid: q.id, score: scores[q.id], note: notes[q.id] || "" })) };
      const res = visitor ? await DB.rpc("rota_visitor_feedback", { p_entry: { ...entry, name: visitor.name || "" } })
                          : await DB.rpc("rota_feedback_submit", { p_token: DB.token, p_entry: entry });""")
sub("""        const g2 = [...given, { day, form: form.id }]; setGiven(g2); clear(); setAnon(false); setFormId("");""",
    """        const g2 = [...given, { day, form: form.id }]; setGiven(g2); clear(); setAnon(false); setFormId(""); if (visitor && onGiven) onGiven(g2);""")

# ───────────────────────── App state / data wiring ─────────────────────────
sub("""  const [standingOrders, setStandingOrders] = useState([]);""",
    """  const [standingOrders, setStandingOrders] = useState([]);
  const [visitors, setVisitors] = useState([]);
  const [visitMode, setVisitMode] = useState(isVisitLink);""")
sub("""  const upStandingOrders = v => { setStandingOrders(v); DB.set("rota-standingorders", v); };""",
    """  const upStandingOrders = v => { setStandingOrders(v); DB.set("rota-standingorders", v); };
  const upVisitors = v => { setVisitors(v); DB.set("rota-visitors", v); };""")
sub("""    setStandingOrders(LS.get("rota-standingorders", []));""",
    """    setStandingOrders(LS.get("rota-standingorders", []));
    setVisitors(LS.get("rota-visitors", []));""")
sub("""        setStandingOrders(g("rota-standingorders", []));""",
    """        setStandingOrders(g("rota-standingorders", []));
        setVisitors(g("rota-visitors", []));""")
sub(""""rota-poster":setPoster, "rota-standingorders":setStandingOrders };""",
    """"rota-poster":setPoster, "rota-standingorders":setStandingOrders, "rota-visitors":setVisitors };""")
sub("""fbQuestions,donors,poster,standingOrders}}/>}""", """fbQuestions,donors,poster,standingOrders,visitors}}/>}""")

# Requests badge: admins also count visitors waiting for a volunteer answer
sub("""    + pendingApprovals;
  // For the admin: swap requests""", """    + pendingApprovals
    + (isAdmin ? visitors.filter(v => v && v.volunteer === "pending").length : 0);
  // For the admin: swap requests""")

# Requests screen
sub("""currentUser={currentUser} isAdmin={isAdmin} canManage={canManage}/>}""",
    """currentUser={currentUser} isAdmin={isAdmin} canManage={canManage} visitors={visitors} upVisitors={upVisitors}/>}""")
sub("""function RequestsInbox({ rotas, upRotas, allSlots, members, upMembers, activities, generalOffers, upGeneralOffers, showToast, currentUser, isAdmin, canManage=true }) {""",
    """function RequestsInbox({ rotas, upRotas, allSlots, members, upMembers, activities, generalOffers, upGeneralOffers, showToast, currentUser, isAdmin, canManage=true, visitors=[], upVisitors }) {""")
sub("""    <div className="space-y-4 max-w-4xl">

      {/* ── Registration Requests (admin only) ── */}""", """    <div className="space-y-4 max-w-4xl">

      {isAdmin && upVisitors && <VisitorVolunteerRequests visitors={visitors} upVisitors={upVisitors} members={members} currentUser={currentUser} showToast={showToast}/>}

      {/* ── Registration Requests (admin only) ── */}""")

# Master Data → Members → Visitors
sub("""standingOrders={standingOrders} upStandingOrders={upStandingOrders} userRole={userRole} userName={(currentUser && currentUser.name) || ""}/>}""",
    """standingOrders={standingOrders} upStandingOrders={upStandingOrders} visitors={visitors} upVisitors={upVisitors} userRole={userRole} userName={(currentUser && currentUser.name) || ""}/>}""")
sub("""standingOrders=[], upStandingOrders, userRole="", userName="" }) {""", """standingOrders=[], upStandingOrders, visitors=[], upVisitors, userRole="", userName="" }) {""")
sub("""      {section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config}/>}""",
    """      {section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config}/>}
      {section==="members" && userRole==="admin" && upVisitors && <MDVisitors visitors={visitors} upVisitors={upVisitors} members={members} showToast={showToast}/>}""")

# Settings: the QR card
sub("""      {/* ── Advanced: folded away so they aren't opened by accident ── */}""",
    """      <VisitorQR config={config}/>
      {/* ── Advanced: folded away so they aren't opened by accident ── */}""")

# Auth gate: visitors from the QR code
sub("""  // ── Auth gate ─────────────────────────────────────────────────────────────
  if (!userRole) {""", """  // ── Visitors from the QR code (no sign-in) ────────────────────────────────
  if (!userRole && visitMode) {
    const leave = () => { setVisitMode(false); try { window.history.replaceState(null, "", window.location.pathname); } catch (e) {} };
    return <VisitorApp baseConfig={config} onSignIn={() => { leave(); setAuthMode("member-signin"); }}
      onRegister={m => { Object.assign(SIGNUP_PREFILL, { name: m.name || "", email: m.email || "", phone: m.phone || "" }); leave(); setAuthMode("member-signup"); }}/>;
  }

  // ── Auth gate ─────────────────────────────────────────────────────────────
  if (!userRole) {""")

# Sign-up form starts with an accepted visitor's details
sub("""  var [suName,  setSuName]  = useState("");
  var [suEmail, setSuEmail] = useState("");""", """  var [suName,  setSuName]  = useState(function(){ return SIGNUP_PREFILL.name || ""; });
  var [suEmail, setSuEmail] = useState(function(){ return SIGNUP_PREFILL.email || ""; });""")
sub("""  var [suPhone, setSuPhone] = useState("");""", """  var [suPhone, setSuPhone] = useState(function(){ return SIGNUP_PREFILL.phone || ""; });""")

open(p, "w").write(s); print("ok")
# Follow-up applied directly: Members header shows "🙋 N visitors" (admins); "Copy 1 email" singular.
