// ─── Thank-you poster (Temple Admin → 🖼 Posters) ────────────────────────────
// App data "rota-poster" (admin only) = {
//   settings: { title, charity, city, address, email, phone, website, donate, images:{deity,qr,logo} },
//   sections: [{ id, heading, keys:"abhishek, alankar" | "*" | "", events?:bool, empty }],
//   drafts:   { "YYYY-MM-DD": { headline, texts:{secId:text}, hide:{secId:bool} } } }
// Pick a rota day or special occasion: sponsors (sponsorships + services paid on
// Rota Sheets), the Prasadham provider and the day's events fill the sections.
// Everything can be edited, then made into an A4 landscape PDF to share on WhatsApp.
const POSTER_SECTIONS = [
  { id:"abhi",  heading:"Abhishekam/Alankaram:", keys:"abhishek, alankar", empty:"Devotees" },
  { id:"items", heading:"Pooja Items:",          keys:"*" },
  { id:"anna",  heading:"Annadhanam:",           keys:"annadhan, prasad", prasadham:true },
  { id:"spec",  heading:"Special Services:",     keys:"", events:true },
];
const posterDefaults = config => ({
  title: ((config.fullName || config.orgName || "") + (config.orgName && config.fullName && !config.fullName.includes(config.orgName) ? " (" + config.orgName + ")" : "")).toUpperCase(),
  charity: config.charityNo ? "(Reg.Charity:" + config.charityNo + ")" : "",
  city: "", address: config.location ? "@ " + config.location : "", email: "", phone: "", website: "", donate: "",
  images: {} });
const posterAsset = f => { try { return new URL("poster/" + f, location.href).href; } catch (e) { return "poster/" + f; } };
const ordinalDay = n => n + (n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th","st","nd","rd"][n % 10] || "th");
const posterDate = day => { const d = new Date(day + "T12:00:00");
  return ordinalDay(d.getDate()) + " " + d.toLocaleDateString("en-GB", { month:"long", year:"numeric" }); };
const posterHeadline = row => {
  const d = new Date(row.day + "T12:00:00"), wd = d.toLocaleDateString("en-GB", { weekday:"long" });
  return row.occasions.length ? row.occasions.join(" & ") + " · " + wd + " " + posterDate(row.day) : wd + " Weekly Pooja " + posterDate(row.day);
};
const uniqNames = arr => { const seen = {}, out = [];
  arr.forEach(n => { const t = (n || "").trim(), k = t.toLowerCase(); if (t && !seen[k]) { seen[k] = 1; out.push(t); } }); return out; };

// Who goes where, for one rota day row {day, keys, occasions}
function posterFill(row, sections, { sponsorships = [], rotaSheets = [], rotas = {}, prasadham = [], itineraries = [] }) {
  const sp = [];
  sponsorships.forEach(a => (a.donations || []).forEach(d => {
    const dates = d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d);
    if (dates.includes(row.day)) sp.push({ donor: d.donor, area: a.name });
  }));
  servicePaidOn(rotaSheets, row.day).forEach(x => sp.push({ donor: x.donor, area: (x.area || "").replace(/ · service paid$/, "") }));
  const keysOf = s => (s.keys || "").split(",").map(k => k.trim().toLowerCase()).filter(Boolean);
  const specific = sections.filter(s => keysOf(s).some(k => k !== "*")), any = sections.find(s => keysOf(s).includes("*"));
  const names = {}; sections.forEach(s => names[s.id] = []);
  sp.forEach(x => { const a = (x.area || "").toLowerCase();
    const s = specific.find(s => keysOf(s).some(k => k !== "*" && a.includes(k))) || any;
    if (s) names[s.id].push(x.donor); });
  const prov = row.keys.map(k => (rotas[k] || {}).prasadhamId).filter(Boolean).map(id => (prasadham.find(p => p.id === id) || {}).name);
  const ps = sections.find(s => s.prasadham); if (ps) names[ps.id] = names[ps.id].concat(prov);
  const ev = sections.find(s => s.events);
  if (ev) names[ev.id] = names[ev.id].concat(itineraries.filter(it => it.published && it.date === row.day && !isClosure(it)).map(it => it.title));
  const texts = {}; sections.forEach(s => texts[s.id] = uniqNames(names[s.id]).join(", "));
  return texts;
}

const escP = t => String(t == null ? "" : t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
// The poster as a whole HTML page: 1123 × 794 px (A4 landscape at 96 dpi)
function posterHtml(st, sections, draft) {
  const img = st.images || {};
  const deity = img.deity || posterAsset("deity.jpg"), qr = img.qr || posterAsset("qr.png"), logo = img.logo || "";
  const strip = '<div class="strip">' + Array.from({ length: 13 }, () => '<div class="orn"><i></i></div>').join("") + "</div>";
  const headline = escP(draft.headline || "").replace(/(\d+)(st|nd|rd|th)\b/, "$1<sup>$2</sup>");
  const secs = sections.filter(s => !(draft.hide || {})[s.id]).map(s => {
    const t = ((draft.texts || {})[s.id] || "").trim() || (s.empty || "");
    return t ? '<div class="sec"><div class="h">' + escP(s.heading) + '</div><div class="n">' + escP(t).replace(/\n/g, "<br>") + "</div></div>" : "";
  }).join("");
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fff;font-family:Calibri,"Segoe UI",Candara,Arial,sans-serif}
.poster{width:1123px;height:794px;display:flex;background:#fff;overflow:hidden;position:relative}
.strip{width:52px;height:794px;background:#d9d4cc;display:flex;flex-direction:column;justify-content:space-between;padding:4px 6px}
.orn{height:56px;border:2px solid #8a5a3c;border-radius:6px;background:#f1ece4;display:flex;align-items:center;justify-content:center}
.orn i{display:block;width:22px;height:22px;border:3px solid #8a2b2b;border-radius:50%;background:#e8b84a}
.main{flex:1;display:flex;flex-direction:column;padding:10px 10px 0 10px}
.cols{flex:1;display:flex;gap:10px;min-height:0}
.left{width:390px;background:linear-gradient(180deg,#1747c9,#2f6be0);border:4px solid #fff;outline:2px solid #1747c9;display:flex;flex-direction:column;padding:12px;color:#fff}
.deity{flex:1;min-height:0;overflow:hidden;display:flex;align-items:center;justify-content:center}
.deity img{max-width:100%;max-height:100%}
.contact{display:flex;align-items:flex-end;gap:10px;padding-top:10px}
.contact .lines{flex:1;font-size:17px;font-weight:700;line-height:1.55}
.contact img{width:112px;height:112px;background:#fff;padding:5px;border:3px solid #f5d10a}
.right{flex:1;display:flex;flex-direction:column;align-items:center;text-align:center;min-width:0}
.head{background:#ffeb0a;width:100%;padding:10px 8px 12px}
.head .t{color:#8a1010;font-weight:800;font-size:30px;line-height:1.15}
.head .c{color:#8a1010;font-size:20px;margin-top:4px}
.head .p{color:#8a1010;font-weight:800;font-size:27px;margin-top:2px}
.addr{color:#1b2a4a;font-weight:700;font-size:15px;margin:8px 0 6px}
.thanks{color:#1f4fd1;font-weight:900;font-size:46px;line-height:1.1;margin-bottom:9px;letter-spacing:1px;text-shadow:1px 2px 2px rgba(0,0,0,.25)}
.to{color:#1f4fd1;font-weight:700;font-size:20px;line-height:1.2}
.hl{color:#c0141c;font-weight:800;font-size:22px;margin:2px 8px 0}
.hl sup{font-size:13px}
.body{flex:1;width:100%;min-height:0;overflow:hidden;padding:2px 60px 8px 20px;position:relative;font-size:var(--fs,22px);display:flex;flex-direction:column;justify-content:space-evenly}
.sec{margin-top:.35em}
.sec .h{color:#c0141c;font-weight:800;font-size:1.08em}
.sec .n{color:#1f4fd1;font-weight:700;line-height:1.3}
.logo{position:absolute;right:16px;bottom:96px;width:92px;height:92px;object-fit:contain}
.donate{background:#ffeb0a;color:#8a1010;font-weight:800;font-size:21px;line-height:38px;height:52px;flex:0 0 52px;padding-bottom:14px;display:block;white-space:nowrap;overflow:hidden;text-align:center;padding-left:8px;padding-right:8px;margin:8px -10px 0}
</style></head><body>
<div class="poster">${strip}<div class="main"><div class="cols">
 <div class="left"><div class="deity"><img src="${escP(deity)}" crossorigin="anonymous"></div>
  <div class="contact"><div class="lines">${st.email ? "✉ " + escP(st.email) + "<br>" : ""}${st.phone ? "☎ " + escP(st.phone) + "<br>" : ""}${st.website ? "🌐 " + escP(st.website) : ""}</div>${qr ? '<img src="' + escP(qr) + '" crossorigin="anonymous">' : ""}</div></div>
 <div class="right">
  <div class="head"><div class="t">${escP(st.title)}</div>${st.charity ? '<div class="c">' + escP(st.charity) + "</div>" : ""}${st.city ? '<div class="p">' + escP(st.city) + "</div>" : ""}</div>
  ${st.address ? '<div class="addr">' + escP(st.address) + "</div>" : ""}
  <div class="thanks">THANK YOU</div><div class="to">to all our sponsors of</div><div class="hl">${headline}</div>
  <div class="body" id="pbody">${secs}</div>
 </div></div>
 ${st.donate ? '<div class="donate">' + escP(st.donate) + "</div>" : ""}
</div>${strip}${logo ? '<img class="logo" src="' + escP(logo) + '">' : ""}</div>
<script>(function(){var b=document.getElementById("pbody"),f=22;function fit(){while(b.scrollHeight>b.clientHeight+1&&f>9){f-=.5;b.style.setProperty("--fs",f+"px");}}
fit();Array.prototype.forEach.call(document.images,function(i){i.addEventListener("load",fit);});})();</script>
</body></html>`;
}

async function posterPdf(html, name, portrait = false) {
  await loadScriptOnce("https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js", () => window.html2canvas);
  await loadScriptOnce("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js", () => window.jspdf);
  const frame = document.createElement("iframe");
  frame.style.cssText = "position:fixed;left:-10000px;top:0;width:" + (portrait ? 794 : 1123) + "px;height:" + (portrait ? 1123 : 794) + "px;border:0";
  document.body.appendChild(frame);
  try {
    const doc = frame.contentDocument;
    doc.open(); doc.write(html); doc.close();
    await Promise.all([...doc.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
    await new Promise(r => setTimeout(r, 300));
    const canvas = await window.html2canvas(doc.querySelector(".poster"), { scale: 2, useCORS: true, backgroundColor: "#ffffff" });
    const pdf = new window.jspdf.jsPDF({ orientation: portrait ? "portrait" : "landscape", unit: "mm", format: "a4" });
    pdf.addImage(canvas.toDataURL("image/jpeg", 0.92), "JPEG", 0, 0, portrait ? 210 : 297, portrait ? 297 : 210);
    return new File([pdf.output("blob")], name, { type: "application/pdf" });
  } finally { frame.remove(); }
}

// A picked photo, made smaller and kept as a data URL
const shrinkImage = (file, max = 900) => new Promise((ok, fail) => {
  const r = new FileReader();
  r.onload = () => { const im = new Image();
    im.onload = () => { const k = Math.min(1, max / Math.max(im.width, im.height)), c = document.createElement("canvas");
      c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
      const x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
      ok(c.toDataURL("image/jpeg", 0.85)); };
    im.onerror = () => fail(new Error("That file isn't a picture")); im.src = r.result; };
  r.onerror = () => fail(new Error("Couldn't read the file")); r.readAsDataURL(file);
});


// ── Special occasion invitation (A4 portrait) ──
const fmt12 = t => { const m = /^(\d{1,2})[:.](\d{2})\s*([ap]m)?$/i.exec((t || "").trim()); if (!m) return (t || "").trim();
  let h = parseInt(m[1]), mi = m[2]; const ap = m[3] ? m[3].toLowerCase() : (h >= 12 ? "pm" : "am");
  if (!m[3]) h = h % 12 || 12; return h + (mi !== "00" ? ":" + mi : "") + ap; };
const addHours = (t, hrs) => { const m = /^(\d{1,2})[:.](\d{2})/.exec(t || ""); const n = parseFloat(hrs); if (!m || !n) return "";
  const mins = parseInt(m[1]) * 60 + parseInt(m[2]) + Math.round(n * 60); return String(Math.floor(mins / 60) % 24).padStart(2, "0") + ":" + String(mins % 60).padStart(2, "0"); };
function invFill(row, itineraries, config, st) {
  const its = itineraries.filter(x => x.date === row.day && !isClosure(x));
  const it = its.find(x => x.published) || its[0] || null;
  const start = (it && it.time) || "", end = start ? addHours(start, config.duration) : "";
  const d = new Date(row.day + "T12:00:00");
  return {
    greeting: "Aum Ganeshaya Namaha",
    name: (config.fullName || config.orgName || "") + (config.orgName && config.fullName && !config.fullName.includes(config.orgName) ? " (" + config.orgName + ")" : ""),
    invite: "Invites everyone to celebrate",
    occasion: row.occasions[0] || (it && it.title) || "Weekly Pooja",
    when: d.toLocaleDateString("en-GB", { weekday: "long" }) + ", " + posterDate(row.day) + (start ? ", " + fmt12(start) + (end ? "-" + fmt12(end) : "") : ""),
    venue: st.address || "",
    programme: it ? ((it.items || []).map(x => x.name).filter(Boolean).join("\n") || it.desc || "") : "",
    appeal: (config.orgName || "We") + " welcomes any donation towards\nAnnadhanam/Abhishekam/Flowers/Fruits",
    bank: (st.donate || "").replace(/^\s*to donate:\s*/i, ""),
    contact: [st.email, st.phone].filter(Boolean).length ? "Contact: " + [st.email, st.phone].filter(Boolean).join(" / ") : "",
    pics: [] };
}
function invHtml(st, v) {
  const pics = (v.pics && v.pics.filter(Boolean).length ? v.pics.filter(Boolean) : [(st.images || {}).deity || posterAsset("deity.jpg")]).slice(0, 2);
  const row = (ch, n) => Array.from({ length: n }, () => ch).join("");
  const br = t => escP(t || "").replace(/\n/g, "<br>");
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fff;font-family:Calibri,"Segoe UI",Candara,Arial,sans-serif}
.poster{width:794px;height:1123px;background:#fff200;position:relative;overflow:hidden}
.top{position:absolute;top:2px;left:0;right:0;height:44px;font-size:28px;line-height:44px;text-align:center;white-space:nowrap;overflow:hidden}
.bot{position:absolute;bottom:4px;left:0;right:0;height:44px;font-size:30px;line-height:44px;text-align:center;white-space:nowrap;overflow:hidden}
.side{position:absolute;top:52px;bottom:52px;width:44px;display:flex;flex-direction:column;justify-content:space-between;align-items:center;font-size:28px}
.l{left:8px}.r{right:8px}
.in{position:absolute;left:62px;right:62px;top:50px;bottom:54px;display:flex;flex-direction:column;align-items:center;text-align:center}
.greet{color:#1f3c88;font-weight:800;font-size:28px}
.photos{display:flex;gap:20px;justify-content:center;align-items:center;height:400px;margin:8px 0 10px;width:100%}
.photos img{max-height:100%;max-width:${pics.length > 1 ? 300 : 460}px}
.name{color:#1f4a9c;font-weight:800;font-size:31px;line-height:1.15}
.inv{color:#1f4a9c;font-weight:700;font-size:22px;margin-top:8px}
.occ{color:#c0571a;font-weight:800;font-size:34px;line-height:1.15}
.when{color:#c0571a;font-weight:800;font-size:23px;margin-top:10px}
.venue{color:#1f3c88;font-weight:800;font-size:19px;margin-top:10px}
.prog{color:#1f3c88;font-size:var(--fs,24px);line-height:1.35;flex:1;min-height:0;overflow:hidden;width:100%;display:flex;flex-direction:column;justify-content:center}
.app{display:flex;align-items:center;gap:12px;color:#c0141c;font-size:20px;line-height:1.35}
.app .h{font-size:34px}
</style></head><body><div class="poster">
<div class="top">${row("🌿🌼", 16)}</div>
<div class="side l">${row("<div>🪔</div>", 14)}</div><div class="side r">${row("<div>🪔</div>", 14)}</div>
<div class="in">
 ${v.greeting ? '<div class="greet">' + escP(v.greeting) + "</div>" : ""}
 <div class="photos">${pics.map(u => '<img src="' + escP(u) + '" crossorigin="anonymous">').join("")}</div>
 <div class="name">${escP(v.name)}</div>
 ${v.invite ? '<div class="inv">' + escP(v.invite) + "</div>" : ""}
 <div class="occ">${escP(v.occasion)}</div>
 <div class="when">${escP(v.when).replace(/(\d+)(st|nd|rd|th)\b/, "$1<sup style='font-size:.55em'>$2</sup>")}</div>
 ${v.venue ? '<div class="venue">' + escP(v.venue) + "</div>" : ""}
 <div class="prog" id="pbody"><div>${br(v.programme)}</div></div>
 <div class="app"><span class="h">🙏</span><div>${br(v.appeal)}${v.bank ? "<br>" + br(v.bank) : ""}${v.contact ? "<br>" + br(v.contact) : ""}</div><span class="h">🙏</span></div>
</div>
<div class="bot">${row("🪔", 16)}</div>
</div>
<script>(function(){var b=document.getElementById("pbody"),f=24;function fit(){while(b.scrollHeight>b.clientHeight+1&&f>11){f-=.5;b.style.setProperty("--fs",f+"px");}}
fit();Array.prototype.forEach.call(document.images,function(i){i.addEventListener("load",fit);});})();</script>
</body></html>`;
}

function PosterPreview({ html, portrait = false }) {
  const box = useRef(null);
  const [w, setW] = useState(600);
  useEffect(() => { const el = box.current; if (!el) return;
    const on = () => setW(el.clientWidth); on();
    const ro = window.ResizeObserver ? new ResizeObserver(on) : null; ro ? ro.observe(el) : window.addEventListener("resize", on);
    return () => ro ? ro.disconnect() : window.removeEventListener("resize", on); }, []);
  const W = portrait ? 794 : 1123, H = portrait ? 1123 : 794, k = w / W;
  return (
    <div className="relative">
      <span className="absolute top-2 left-2 z-10 bg-amber-400 text-amber-950 text-[11px] font-black px-2 py-0.5 rounded-full shadow">DRAFT — check before sharing</span>
      <div ref={box} className="w-full overflow-hidden rounded-lg border-2 border-dashed border-amber-300 bg-white" style={{ height: H * k }}>
        <iframe title="Poster preview" srcDoc={html} style={{ width: W, height: H, border: 0, transform: "scale(" + k + ")", transformOrigin: "0 0" }}/>
      </div>
    </div>
  );
}

function MDPosters({ poster = {}, upPoster, config = {}, specials = [], sponsorships = [], rotaSheets = [], rotas = {}, prasadham = [], itineraries = [], showToast }) {
  const st = { ...posterDefaults(config), ...(poster.settings || {}) };
  const sections = poster.sections && poster.sections.length ? poster.sections
    : POSTER_SECTIONS.map(s => s.id === "abhi" ? { ...s, empty: "Devotees of " + (config.orgName || "the temple") } : s);
  const today = localDay(new Date()), y = new Date().getFullYear();
  const rows = (() => { const from = localDay(new Date(Date.now() - 120 * 864e5)), to = localDay(new Date(Date.now() + 60 * 864e5));
    return rotaDayRows(y - 1, y + 1, specials).filter(r => r.day >= from && r.day <= to); })();
  const past = rows.filter(r => r.day <= today);
  const [day, setDay] = useState(() => (past[past.length - 1] || rows[0] || { day: today }).day);
  const row = rows.find(r => r.day === day) || { day, keys: [], occasions: [] };
  const fresh = () => ({ headline: posterHeadline(row), texts: posterFill(row, sections, { sponsorships, rotaSheets, rotas, prasadham, itineraries }), hide: {} });
  const [draft, setDraft] = useState(() => (poster.drafts || {})[day] || fresh());
  const pick = d => { save(); setDay(d); const r = rows.find(x => x.day === d) || { day: d, keys: [], occasions: [] };
    setDraft((poster.drafts || {})[d] || { headline: posterHeadline(r), texts: posterFill(r, sections, { sponsorships, rotaSheets, rotas, prasadham, itineraries }), hide: {} }); };
  const save = (patch = {}) => { const drafts = { ...(poster.drafts || {}), [day]: draft };
    const keep = Object.keys(drafts).sort().slice(-20).reduce((o, k) => (o[k] = drafts[k], o), {});
    upPoster({ ...poster, ...patch, drafts: keep }); };
  const setSt = (k, v) => upPoster({ ...poster, settings: { ...st, [k]: v } });
  const setImg = async (k, file) => { if (!file) return;
    try { const url = await shrinkImage(file, k === "qr" ? 500 : 900); upPoster({ ...poster, settings: { ...st, images: { ...(st.images || {}), [k]: url } } }); showToast("Picture updated"); }
    catch (e) { showToast(e.message, "error"); } };
  const setSec = (id, k, v) => upPoster({ ...poster, sections: sections.map(s => s.id === id ? { ...s, [k]: v } : s) });
  const html = posterHtml(st, sections, draft);
  const fileName = "Thank you poster " + day + ".pdf";
  const make = async () => { save(); return posterPdf(html, fileName); };
  const download = async () => { try { const f = await make(); const a = document.createElement("a"); a.href = URL.createObjectURL(f); a.download = f.name; a.click(); }
    catch (e) { showToast(e.message || "Couldn't make the PDF", "error"); } };
  const [setOpen, setSetOpen] = useState(!(poster.settings && poster.settings.email));
  const [folds, setFolds] = useState({ thanks: false, invite: false });
  const tog = k => setFolds({ ...folds, [k]: !folds[k] });
  // Invitation: upcoming days, the next special occasion first
  const ahead = (() => { const to = localDay(new Date(Date.now() + 200 * 864e5)); return rotaDayRows(y, y + 1, specials).filter(r => r.day >= today && r.day <= to); })();
  const [iday, setIday] = useState(() => (ahead.find(r => r.occasions.length) || ahead[0] || { day: today }).day);
  const irow = ahead.find(r => r.day === iday) || { day: iday, keys: [], occasions: [] };
  const [inv, setInv] = useState(() => (poster.invites || {})[iday] || invFill(irow, itineraries, config, st));
  const saveInv = () => { const all = { ...(poster.invites || {}), [iday]: inv };
    upPoster({ ...poster, invites: Object.keys(all).sort().slice(-10).reduce((o, k) => (o[k] = all[k], o), {}) }); };
  const pickInv = d => { saveInv(); setIday(d); const r = ahead.find(x => x.day === d) || { day: d, keys: [], occasions: [] };
    setInv((poster.invites || {})[d] || invFill(r, itineraries, config, st)); };
  const invPage = invHtml(st, inv);
  const invName = (inv.occasion || "Invitation") + " " + iday + ".pdf";
  const makeInv = async () => { saveInv(); return posterPdf(invPage, invName, true); };
  const downloadInv = async () => { try { const f = await makeInv(); const a = document.createElement("a"); a.href = URL.createObjectURL(f); a.download = f.name; a.click(); }
    catch (e) { showToast(e.message || "Couldn't make the PDF", "error"); } };
  const setInvPic = async (i, file) => { if (!file) return;
    try { const url = await shrinkImage(file, 900); const pics = (inv.pics || []).slice(); pics[i] = url; setInv({ ...inv, pics }); }
    catch (e) { showToast(e.message, "error"); } };
  const ic = "w-full border border-slate-200 rounded-lg px-2.5 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const lbl = "block text-xs font-semibold text-slate-600";
  const dayLabel = r => new Date(r.day + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short", year:"numeric" }) + (r.occasions.length ? " · " + r.occasions.join(", ") : "") + (r.day > today ? " (coming)" : "");
  const imgRow = (k, label, def) => (
    <div className="flex items-center gap-2">
      <img src={(st.images || {})[k] || def || ""} alt="" className={"w-12 h-12 object-contain rounded border border-slate-200 bg-slate-50 " + (((st.images || {})[k] || def) ? "" : "invisible")}/>
      <div className="flex-1 text-xs font-semibold text-slate-600">{label}</div>
      <label className="text-xs bg-white border border-slate-200 hover:bg-slate-50 px-2.5 py-1.5 rounded-lg font-semibold cursor-pointer">Change…
        <input type="file" accept="image/*" className="hidden" onChange={e => { setImg(k, e.target.files[0]); e.target.value = ""; }}/></label>
      {(st.images || {})[k] && <button onClick={() => upPoster({ ...poster, settings: { ...st, images: { ...st.images, [k]: "" } } })} className="text-xs text-red-500">{def ? "Reset" : "Remove"}</button>}
    </div>);

  return (
    <div className="space-y-4">
      <p className="text-xs text-slate-500 px-1">Pick a poster and a day. The app fills in the details from the rota, sponsorships, Prasadham and the Event Schedule as a <b>draft</b> — check and change any wording, then make the PDF or send it on WhatsApp.</p>
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm">
        <button onClick={() => tog("thanks")} className="w-full flex items-center gap-2 p-4 text-left">
          <span className="text-lg">🙏</span>
          <span className="flex-1 min-w-0"><span className="block font-bold text-slate-800 text-sm">Thank-you poster</span><span className="block text-xs text-slate-500">Thanks the sponsors of a rota day or occasion · A4 landscape</span></span>
          <span className={"text-xs font-bold px-3 py-1.5 rounded-lg " + (folds.thanks ? "bg-slate-100 text-slate-600" : "bg-indigo-600 text-white")}>{folds.thanks ? "Hide ▲" : "Open ▼"}</span>
        </button>
        {folds.thanks && <div className="px-4 pb-4">
        <div className="grid md:grid-cols-5 gap-4">
          <div className="md:col-span-2 space-y-3">
            <label className={lbl}>Rota day / occasion
              <select value={day} onChange={e => pick(e.target.value)} className={ic}>
                {rows.slice().reverse().map(r => <option key={r.day} value={r.day}>{dayLabel(r)}</option>)}
              </select></label>
            <label className={lbl}>Line under "to all our sponsors of"
              <input value={draft.headline} onChange={e => setDraft({ ...draft, headline: e.target.value })} className={ic}/></label>
            {sections.map(s => (
              <div key={s.id} className="rounded-lg border border-slate-200 p-2 space-y-1">
                <div className="flex items-center gap-2">
                  <input value={s.heading} onChange={e => setSec(s.id, "heading", e.target.value)} className="flex-1 min-w-0 text-sm font-bold text-red-700 bg-transparent border-b border-dashed border-slate-200 focus:outline-none" aria-label="Heading"/>
                  <label className="text-[11px] text-slate-500 flex items-center gap-1 whitespace-nowrap"><input type="checkbox" checked={!(draft.hide || {})[s.id]} onChange={e => setDraft({ ...draft, hide: { ...(draft.hide || {}), [s.id]: !e.target.checked } })}/> Show</label>
                </div>
                <textarea rows={2} value={(draft.texts || {})[s.id] || ""} onChange={e => setDraft({ ...draft, texts: { ...(draft.texts || {}), [s.id]: e.target.value } })}
                  placeholder={s.empty ? "Empty — shows “" + s.empty + "”" : "Nobody yet — type names, or untick Show"} className={ic + " text-indigo-800"}/>
              </div>))}
            <div className="flex flex-wrap gap-2">
              <button onClick={() => { setDraft(fresh()); showToast("Filled again from the rota and sponsorships"); }} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-2 rounded-lg font-semibold">↻ Fill again from data</button>
              <button onClick={() => { save(); showToast("Saved"); }} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-2 rounded-lg font-semibold">Save</button>
            </div>
          </div>
          <div className="md:col-span-3 space-y-2">
            <PosterPreview html={html}/>
            <div className="flex flex-wrap gap-2 justify-end">
              <button onClick={download} className="text-sm bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-1.5 rounded-lg font-semibold">⬇ PDF</button>
              <WaPdfButton make={make} text={"🙏 Thank you to all our sponsors of " + draft.headline} showToast={showToast}/>
            </div>
            <p className="text-[11px] text-slate-400 text-right">On a phone: tap WhatsApp, then Send PDF, and choose the group.</p>
          </div>
        </div>
        </div>}
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm">
        <button onClick={() => tog("invite")} className="w-full flex items-center gap-2 p-4 text-left">
          <span className="text-lg">🪔</span>
          <span className="flex-1 min-w-0"><span className="block font-bold text-slate-800 text-sm">Special occasion invitation</span><span className="block text-xs text-slate-500">Invites everyone to a festival or special pooja · A4 portrait</span></span>
          <span className={"text-xs font-bold px-3 py-1.5 rounded-lg " + (folds.invite ? "bg-slate-100 text-slate-600" : "bg-indigo-600 text-white")}>{folds.invite ? "Hide ▲" : "Open ▼"}</span>
        </button>
        {folds.invite && <div className="px-4 pb-4">
        <div className="grid md:grid-cols-5 gap-4">
          <div className="md:col-span-3 space-y-2">
            <label className={lbl}>Occasion / day
              <select value={iday} onChange={e => pickInv(e.target.value)} className={ic}>
                {ahead.map(r => <option key={r.day} value={r.day}>{dayLabel(r)}</option>)}
              </select></label>
            {[["greeting", "Top line"], ["name", "Temple name"], ["invite", "Invitation line"], ["occasion", "Occasion"], ["when", "Date and time"], ["venue", "Venue"]].map(([k, l]) => (
              <label key={k} className={lbl}>{l}<input value={inv[k] || ""} onChange={e => setInv({ ...inv, [k]: e.target.value })} className={ic}/></label>))}
            {[["programme", "Programme (one per line)", 4], ["appeal", "Donation appeal", 2], ["bank", "Bank details", 1], ["contact", "Contact", 1]].map(([k, l, n]) => (
              <label key={k} className={lbl}>{l}<textarea rows={n} value={inv[k] || ""} onChange={e => setInv({ ...inv, [k]: e.target.value })} className={ic}/></label>))}
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-semibold text-slate-600">Pictures:</span>
              {[0, 1].map(i => (
                <span key={i} className="inline-flex items-center gap-1">
                  <label className="text-xs bg-white border border-slate-200 hover:bg-slate-50 px-2.5 py-1.5 rounded-lg font-semibold cursor-pointer">{(inv.pics || [])[i] ? "Change " : "Add "}picture {i + 1}
                    <input type="file" accept="image/*" className="hidden" onChange={e => { setInvPic(i, e.target.files[0]); e.target.value = ""; }}/></label>
                  {(inv.pics || [])[i] && <button onClick={() => { const pics = (inv.pics || []).slice(); pics[i] = ""; setInv({ ...inv, pics }); }} className="text-xs text-red-500">×</button>}
                </span>))}
              <span className="text-[11px] text-slate-400">No pictures: the main picture is used.</span>
            </div>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => { setInv({ ...invFill(irow, itineraries, config, st), pics: inv.pics || [] }); showToast("Filled again from the Event Schedule"); }} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-2 rounded-lg font-semibold">↻ Fill again from data</button>
              <button onClick={() => { saveInv(); showToast("Saved"); }} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-2 rounded-lg font-semibold">Save</button>
            </div>
          </div>
          <div className="md:col-span-2 space-y-2">
            <PosterPreview html={invPage} portrait/>
            <div className="flex flex-wrap gap-2 justify-end">
              <button onClick={downloadInv} className="text-sm bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-1.5 rounded-lg font-semibold">⬇ PDF</button>
              <WaPdfButton make={makeInv} text={"🪔 " + (inv.name || "") + " invites everyone to celebrate " + (inv.occasion || "") + " — " + (inv.when || "")} showToast={showToast}/>
            </div>
          </div>
        </div>
        </div>}
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm">
        <button onClick={() => setSetOpen(!setOpen)} className="w-full flex items-center gap-2 p-4 text-left">
          <span className="font-bold text-slate-800 text-sm flex-1">⚙️ Poster details — name, contacts, pictures, sections (all posters)</span>
          <span className={"text-xs font-bold px-3 py-1.5 rounded-lg " + (setOpen ? "bg-slate-100 text-slate-600" : "bg-indigo-600 text-white")}>{setOpen ? "Hide ▲" : "Show ▼"}</span>
        </button>
        {setOpen && <div className="px-4 pb-4 space-y-3">
          <p className="text-xs text-slate-500">Set once; used on every poster.</p>
          <div className="grid sm:grid-cols-2 gap-2">
            {[["title", "Temple name (yellow box)"], ["charity", "Charity line"], ["city", "Town line"], ["address", "Address"],
              ["email", "Email"], ["phone", "Phone"], ["website", "Website"], ["donate", "Donation line (yellow bar)"]].map(([k, l]) => (
              <label key={k} className={lbl}>{l}<input defaultValue={st[k] || ""} onBlur={e => { if (e.target.value !== (st[k] || "")) setSt(k, e.target.value); }}
                placeholder={{ city:"e.g. Milton Keynes, U.K.", email:"e.g. temple@example.com", phone:"e.g. 07…", website:"e.g. www.example.org", donate:"e.g. To Donate: <account name>, <bank> <sort code> / <account>" }[k] || ""} className={ic}/></label>))}
          </div>
          <div className="space-y-2">
            {imgRow("deity", "Main picture (thank-you left panel; invitation default)", posterAsset("deity.jpg"))}
            {imgRow("qr", "QR code", posterAsset("qr.png"))}
            {imgRow("logo", "Sponsor logo (optional, bottom right)", "")}
          </div>
          <div className="space-y-1">
            <div className="text-xs font-bold text-slate-500 uppercase tracking-wider">Which sponsorships go in which section</div>
            <p className="text-[11px] text-slate-500">Words to look for in the sponsored item's name (comma between). <b>*</b> = everything else. Annadhanam also gets the day's Prasadham provider; Special Services gets the day's published Event Schedule.</p>
            {sections.map(s => (
              <div key={s.id} className="grid grid-cols-12 gap-2 items-center">
                <span className="col-span-4 text-xs font-semibold text-red-700 truncate">{s.heading}</span>
                <input value={s.keys || ""} onChange={e => setSec(s.id, "keys", e.target.value)} placeholder={s.events ? "(events)" : "words…"} className={ic + " col-span-5"}/>
                <input value={s.empty || ""} onChange={e => setSec(s.id, "empty", e.target.value)} placeholder="If nobody: (hide)" title="Shown when nobody is listed" className={ic + " col-span-3"}/>
              </div>))}
          </div>
        </div>}
      </div>
    </div>
  );
}

