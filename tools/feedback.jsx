// ─── Feedback ────────────────────────────────────────────────────────────────
// Forms: app data "rota-fbquestions" = { forms:[{ id, title, kind:"standard"|"special",
//   days:["YYYY-MM-DD"] (special: the occasions it is for), questions:[{id,text}], published }] }.
// The first version ({ questions, published }) reads as one standard form, id "standard".
// Answers are kept on the server (supabase/feedback.sql + feedback-forms.sql):
// rota_feedback_submit / rota_feedback_mine for members, rota_feedback_list /
// rota_feedback_delete for admins. Anonymous answers carry no name or id.
// A member answers each form once per rota day; on a special occasion they may
// give both the standard form and the occasion's special form.
const FB_BLANK = { forms: [] };
const fbForms = fb => !fb ? [] : Array.isArray(fb.forms) ? fb.forms
  : (fb.questions || []).length || fb.published ? [{ id:"standard", title:"Standard feedback", kind:"standard", days:[], questions: fb.questions || [], published: !!fb.published }] : [];
// Published forms that apply to a day: every standard form, and special forms for that day
const fbFormsFor = (forms, day) => forms.filter(f => f.published && (f.questions || []).length && (f.kind !== "special" || (f.days || []).includes(day)))
  .sort((a, b) => (a.kind === "special" ? 0 : 1) - (b.kind === "special" ? 0 : 1));

// Scores per question (by id, latest wording) and overall = mean of the question averages
function feedbackStats(items, questions = []) {
  const per = {};
  (items || []).forEach(it => (it.answers || []).forEach(a => {
    const q = per[a.qid] || (per[a.qid] = { qid: a.qid, text: a.text, sum: 0, n: 0, notes: [] });
    q.sum += Number(a.score) || 0; q.n++;
    if (a.note) q.notes.push({ note: a.note, score: a.score, day: it.day, name: it.name });
  }));
  const order = questions.map(q => q.id);
  const list = Object.values(per).map(q => ({ ...q, text: (questions.find(x => x.id === q.qid) || {}).text || q.text, avg: q.n ? q.sum / q.n : 0 }))
    .sort((a, b) => (order.indexOf(a.qid) + 1 || 999) - (order.indexOf(b.qid) + 1 || 999));
  const overall = list.length ? list.reduce((t, q) => t + q.avg, 0) / list.length : 0;
  return { list, overall, count: (items || []).length };
}

function Stars({ value = 0, onChange, size = "text-2xl" }) {
  return (
    <span className="inline-flex gap-0.5" role="radiogroup">
      {[1, 2, 3, 4, 5].map(n => (
        <button key={n} type="button" onClick={onChange ? () => onChange(n) : undefined} disabled={!onChange}
          aria-label={n + " star" + (n > 1 ? "s" : "")} aria-checked={value === n} role="radio"
          className={size + " leading-none px-0.5 " + (n <= value ? "text-amber-400" : "text-slate-200") + (onChange ? " hover:scale-110 transition-transform" : "")}>★</button>
      ))}
    </span>
  );
}
const starsText = v => v ? v.toFixed(1) : "—";
const fbDayLabel = (day, occ) => new Date(day + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }) + (occ ? " — " + occ : "");

// Feedback days, newest first: the last 4 finished rota Sundays, plus finished
// special occasions of the last 4 months (closed days left out)
function feedbackDays(specials, itineraries) {
  const today = localDay(new Date());
  const from = new Date(); from.setDate(from.getDate() - 120); const fromDay = localDay(from);
  const y = new Date().getFullYear();
  const rows = rotaDayRows(y - 1, y, specials).filter(r => r.day < today && r.day >= fromDay && !closedOn(itineraries, r.day)).reverse();
  const sundays = rows.filter(r => new Date(r.day + "T12:00:00").getDay() === 0).slice(0, 4).map(r => r.day);
  return rows.filter(r => sundays.includes(r.day) || r.occasions.length)
    .map(r => ({ day: r.day, occasion: r.occasions.join(" & "), label: fbDayLabel(r.day, r.occasions.join(" & ")) }));
}

// ── Members: Feedback tab ──
function VolunteerFeedback({ fb = FB_BLANK, specials = [], itineraries = [], showToast }) {
  const forms = fbForms(fb);
  const [given, setGiven] = useState([]);   // [{day, form}]
  const [day, setDay] = useState("");
  const [formId, setFormId] = useState("");
  const [scores, setScores] = useState({});
  const [notes, setNotes] = useState({});
  const [noteOpen, setNoteOpen] = useState({});
  const [comment, setComment] = useState("");
  const [anon, setAnon] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  useEffect(() => {
    if (!isConfigured() || !DB.token) return;
    DB.rpc("rota_feedback_mine", { p_token: DB.token })
      .then(r => { if (r && r.given) setGiven(r.given); else if (r && r.days) setGiven(r.days.map(d => ({ day: d, form: "standard" }))); }).catch(() => {});
  }, []);
  const done = (d, f) => given.some(g => g.day === d && g.form === f);
  const openFor = d => fbFormsFor(forms, d).filter(f => !done(d, f.id));
  const days = feedbackDays(specials, itineraries).filter(d => openFor(d.day).length);
  const avail = day ? openFor(day) : [];
  const form = avail.find(f => f.id === formId) || avail[0] || null;
  const qs = form ? form.questions : [];
  const clear = () => { setScores({}); setNotes({}); setNoteOpen({}); setComment(""); setErr(""); };
  const pickDay = d => { setDay(d); setFormId(""); clear(); };
  const pickForm = id => { setFormId(id); clear(); };
  const missing = qs.filter(q => !scores[q.id]).length;
  const anyOpen = forms.some(f => f.published && (f.questions || []).length);
  const submit = async () => {
    if (!day || !form) { setErr("Choose the rota day you are giving feedback for"); return; }
    if (missing) { setErr("Please give 1 to 5 stars for every question"); return; }
    setBusy(true); setErr("");
    const d = days.find(x => x.day === day) || {};
    try {
      const res = await DB.rpc("rota_feedback_submit", { p_token: DB.token, p_entry: {
        formId: form.id, day, occasion: d.occasion || "", anonymous: anon, comment,
        answers: qs.map(q => ({ qid: q.id, score: scores[q.id], note: notes[q.id] || "" })) } });
      if (res && res.ok) {
        showToast("Thank you — your feedback has been sent" + (anon ? " anonymously" : ""));
        const g2 = [...given, { day, form: form.id }]; setGiven(g2); clear(); setAnon(false); setFormId("");
        if (!fbFormsFor(forms, day).some(f => !g2.some(g => g.day === day && g.form === f.id))) setDay("");
      } else setErr((res && res.error) || "Couldn't send your feedback");
    } catch (e) {
      setErr(/404|rota_feedback/.test(e.message || "") ? "Feedback isn't switched on yet — please ask the admin" : "Couldn't reach the server — check the connection");
    }
    setBusy(false);
  };
  return (
    <div className="space-y-3 max-w-2xl">
      <Fold icon="⭐" title="Share your feedback">
        {!anyOpen ? <p className="text-sm text-slate-500">There's no feedback form open at the moment.</p>
        : days.length === 0 ? <p className="text-sm text-slate-500">Thank you — you've given feedback for every recent rota day.</p>
        : <>
          <p className="text-xs text-slate-500">Tell the SSVM committee how a finished rota day or special occasion went. Rate each question from 1 to 5 stars; notes are optional.</p>
          <label className="block text-xs font-semibold text-slate-600">Rota day or special occasion *
            <select value={day} onChange={e => pickDay(e.target.value)}
              className="mt-1 w-full border border-slate-200 rounded-lg px-3 py-2.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300">
              <option value="">Choose a day…</option>
              {days.map(d => <option key={d.day} value={d.day}>{d.label}</option>)}
            </select></label>
          {avail.length > 1 && (
            <div>
              <div className="text-xs font-semibold text-slate-600 mb-1">Which feedback? <span className="font-normal text-slate-400">— you can give each one</span></div>
              <div className="flex flex-wrap gap-1.5">
                {avail.map(f => (
                  <button key={f.id} onClick={() => pickForm(f.id)}
                    className={"px-3 py-1.5 rounded-lg text-xs font-semibold border " + (form && form.id === f.id ? (f.kind === "special" ? "bg-violet-600 text-white border-violet-600" : "bg-indigo-600 text-white border-indigo-600") : "bg-white text-slate-600 border-slate-200")}>
                    {f.kind === "special" ? "⭐ " : ""}{f.title}</button>))}
              </div>
            </div>)}
          {form && <>
            {avail.length === 1 && form.kind === "special" && <div className="text-xs font-bold text-violet-700">⭐ {form.title}</div>}
            <div className="space-y-2">
              {qs.map((q, i) => (
                <div key={q.id} className="border border-slate-200 rounded-xl p-3">
                  <div className="text-sm font-semibold text-slate-800">{i + 1}. {q.text}</div>
                  <div className="flex items-center justify-between gap-2 mt-1.5 flex-wrap">
                    <Stars value={scores[q.id] || 0} onChange={n => setScores(prev => ({ ...prev, [q.id]: n }))}/>
                    {!noteOpen[q.id] && <button onClick={() => setNoteOpen({ ...noteOpen, [q.id]: true })} className="text-xs text-indigo-600 font-semibold">+ Add a note</button>}
                  </div>
                  {noteOpen[q.id] && <textarea value={notes[q.id] || ""} onChange={e => setNotes({ ...notes, [q.id]: e.target.value.slice(0, 500) })}
                    rows={2} placeholder="Why this score? (optional)" autoFocus
                    className="mt-2 w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 resize-none"/>}
                </div>
              ))}
            </div>
            <label className="block text-xs font-semibold text-slate-600">Anything else? (optional)
              <textarea value={comment} onChange={e => setComment(e.target.value.slice(0, 1000))} rows={2}
                className="mt-1 w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 resize-none"/></label>
            <div className="flex bg-slate-100 rounded-xl p-1 gap-1">
              {[[false, "👤 Send with my name"], [true, "🕶️ Send anonymously"]].map(([v, l]) => (
                <button key={String(v)} onClick={() => setAnon(v)}
                  className={"flex-1 py-2 rounded-lg text-xs font-semibold " + (anon === v ? "bg-white text-indigo-700 shadow-sm" : "text-slate-500")}>{l}</button>))}
            </div>
            {anon && <p className="text-[11px] text-slate-400 -mt-1">Your name isn't saved with the answers. The app only remembers that you've given this feedback for the day, so it isn't asked twice.</p>}
          </>}
          {err && <div className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
          <button onClick={submit} disabled={busy} className="w-full bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl py-2.5 text-sm font-bold disabled:opacity-60">
            {busy ? "Sending…" : "Submit feedback"}</button>
        </>}
      </Fold>
    </div>
  );
}

// ── Master Data → Feedback: forms (standard / special occasion), questions, publish, results ──
function MDFeedback({ fb = FB_BLANK, upFb, showToast, specials = [] }) {
  const forms = fbForms(fb);
  const [editId, setEditId] = useState(null);
  const [text, setText] = useState("");
  const [qEdit, setQEdit] = useState(null);
  const [qText, setQText] = useState("");
  const [otherDay, setOtherDay] = useState("");
  const [items, setItems] = useState(null);
  const [loadErr, setLoadErr] = useState("");
  const [showAll, setShowAll] = useState(false);
  const [resForm, setResForm] = useState("all");
  const saveForms = (next, msg) => { upFb({ forms: next }); if (msg) showToast(msg); };
  const saveForm = (id, patch, msg) => saveForms(forms.map(f => f.id === id ? { ...f, ...patch } : f), msg);
  const load = () => {
    if (!isConfigured() || !DB.token) return;
    DB.rpc("rota_feedback_list", { p_token: DB.token })
      .then(r => { if (r && r.items) { setItems(r.items); setLoadErr(""); } else setLoadErr((r && r.error) || ""); })
      .catch(e => setLoadErr(/404|rota_feedback/.test(e.message || "") ? "Run supabase/feedback.sql and feedback-forms.sql to collect answers" : "Couldn't load the answers"));
  };
  useEffect(load, []);
  const formOf = it => it.form || "standard";
  const newForm = kind => {
    const f = { id: uid(), title: kind === "special" ? "Special occasion feedback" : "Standard feedback", kind, days: [], questions: [], published: false };
    saveForms([...forms, f]); setEditId(f.id);
  };
  const delForm = f => { if (window.confirm("Delete the form \"" + f.title + "\"? Answers already given are kept.")) { saveForms(forms.filter(x => x.id !== f.id), "Form deleted"); if (editId === f.id) setEditId(null); } };
  const publish = (f, on) => {
    if (on && !(f.questions || []).length) { showToast("Add a question first", "error"); return; }
    if (on && f.kind === "special" && !(f.days || []).length) { showToast("Choose the occasion this form is for", "error"); return; }
    saveForm(f.id, { published: on, publishedAt: on ? new Date().toISOString() : f.publishedAt }, on ? "\"" + f.title + "\" published" : "\"" + f.title + "\" unpublished");
  };
  const removeAnswer = async id => {
    if (!window.confirm("Delete this feedback?")) return;
    const r = await DB.rpc("rota_feedback_delete", { p_token: DB.token, p_id: id }).catch(() => null);
    if (r && r.ok) { setItems(items.filter(x => x.id !== id)); showToast("Feedback deleted"); } else showToast("Couldn't delete", "error");
  };
  const allQs = forms.flatMap(f => f.questions || []);
  const fmtDay = d => new Date(d + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric" });
  const ic = "border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300";
  // Special occasions to link a form to: the last 4 months and the year ahead
  const lo = new Date(); lo.setDate(lo.getDate() - 120); const hi = new Date(); hi.setDate(hi.getDate() + 365);
  const occasions = specials.filter(sp => { const d = new Date(sp.date); return d >= lo && d <= hi; })
    .map(sp => ({ day: localDay(sp.date), label: sp.label || sp.tag || "Special" })).sort((a, b) => a.day < b.day ? -1 : 1);

  const ed = forms.find(f => f.id === editId);
  const resItems = (items || []).filter(it => resForm === "all" || formOf(it) === resForm);
  const st = feedbackStats(resItems, resForm === "all" ? allQs : ((forms.find(f => f.id === resForm) || {}).questions || []));
  const byDay = Object.values(resItems.reduce((m, it) => {
    const g = m[it.day] || (m[it.day] = { day: it.day, occasion: it.occasion, items: [] }); g.items.push(it); return m; }, {}))
    .map(g => ({ ...g, score: feedbackStats(g.items, allQs).overall })).sort((a, b) => a.day < b.day ? 1 : -1);
  const shown = showAll ? resItems : resItems.slice(0, 10);
  const formTitles = Object.fromEntries([...(items || []).map(it => [formOf(it), it.formTitle || "Standard feedback"]), ...forms.map(f => [f.id, f.title])]);

  return (
    <div className="space-y-5 max-w-4xl">
      {/* ── Forms ── */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">
        <div className="flex items-center gap-2 flex-wrap">
          <h2 className="text-lg font-bold text-slate-800 flex-1">⭐ Feedback forms</h2>
          <button onClick={() => newForm("standard")} className="text-xs bg-indigo-600 text-white px-3 py-2 rounded-lg font-bold">+ Standard form</button>
          <button onClick={() => newForm("special")} className="text-xs bg-violet-600 text-white px-3 py-2 rounded-lg font-bold">+ Special occasion form</button>
        </div>
        <p className="text-xs text-slate-500">A <b>standard</b> form is offered for every finished rota day. A <b>special occasion</b> form is offered only for the occasions you link it to — members can give both on those days. Only published forms are shown to members.</p>
        {forms.length === 0 && <p className="text-sm text-slate-400 italic">No forms yet — start with a standard form.</p>}
        <div className="space-y-2">
          {forms.map(f => {
            const fs = feedbackStats((items || []).filter(it => formOf(it) === f.id), f.questions);
            return (
              <div key={f.id} className={"border rounded-xl p-3 " + (editId === f.id ? "border-indigo-300 ring-1 ring-indigo-200" : "border-slate-200")}>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-lg">{f.kind === "special" ? "⭐" : "📋"}</span>
                  <div className="flex-1 min-w-0">
                    <div className="font-semibold text-slate-800 text-sm">{f.title}</div>
                    <div className="text-xs text-slate-500">{f.kind === "special" ? "Special occasion" : "Standard · every rota day"} · {nOf((f.questions || []).length, "question", "questions")}
                      {fs.count ? " · " + nOf(fs.count, "response", "responses") + " · ★ " + starsText(fs.overall) : ""}</div>
                    {f.kind === "special" && <div className="text-xs text-violet-700 mt-0.5">{(f.days || []).length ? (f.days || []).map(d => fbDayLabel(d, (occasions.find(o => o.day === d) || {}).label)).join(" · ") : "No occasion chosen yet"}</div>}
                  </div>
                  <span className={"text-[11px] font-bold px-2 py-0.5 rounded-full " + (f.published ? "bg-emerald-100 text-emerald-700" : "bg-slate-100 text-slate-500")}>{f.published ? "● Published" : "Draft"}</span>
                </div>
                <div className="flex gap-1.5 justify-end mt-2">
                  <button onClick={() => setEditId(editId === f.id ? null : f.id)} className="text-xs bg-slate-100 text-slate-700 px-3 py-1.5 rounded-lg font-semibold">{editId === f.id ? "Close" : "Edit"}</button>
                  <button onClick={() => publish(f, !f.published)} className={"text-xs px-3 py-1.5 rounded-lg font-bold " + (f.published ? "bg-slate-100 text-slate-700" : "bg-emerald-600 text-white")}>{f.published ? "Unpublish" : "Publish"}</button>
                  <button onClick={() => delForm(f)} className="text-xs bg-red-50 text-red-600 px-3 py-1.5 rounded-lg font-semibold">Delete</button>
                </div>
              </div>);
          })}
        </div>
      </div>

      {/* ── Edit one form ── */}
      {ed && (
        <div className="bg-white rounded-2xl border border-indigo-200 shadow-sm p-4 space-y-3">
          <div className="flex items-center gap-2"><h3 className="font-bold text-slate-800 flex-1">✏️ Edit form</h3>
            <button onClick={() => setEditId(null)} className="text-sm text-slate-400">✕</button></div>
          <label className="block text-xs font-semibold text-slate-500">Title
            <input key={ed.id} defaultValue={ed.title} onBlur={e => { const t = e.target.value.trim(); if (t && t !== ed.title) saveForm(ed.id, { title: t }, "Title saved"); }}
              onKeyDown={e => { if (e.key === "Enter") e.target.blur(); }} className={ic + " w-full mt-1"}/></label>
          <div className="flex bg-slate-100 rounded-xl p-1 gap-1">
            {[["standard", "📋 Standard — every rota day"], ["special", "⭐ Special occasion"]].map(([k, l]) => (
              <button key={k} onClick={() => saveForm(ed.id, { kind: k })}
                className={"flex-1 py-2 rounded-lg text-xs font-semibold " + (ed.kind === k ? "bg-white text-indigo-700 shadow-sm" : "text-slate-500")}>{l}</button>))}
          </div>
          {ed.kind === "special" && (
            <div className="space-y-2">
              <div className="text-xs font-semibold text-slate-500">Which occasion(s) is this form for?</div>
              <div className="flex flex-wrap gap-1.5">
                {occasions.length === 0 && <span className="text-xs text-slate-400">No special occasions in Assignments around now — add a date below.</span>}
                {[...occasions, ...(ed.days || []).filter(d => !occasions.some(o => o.day === d)).map(d => ({ day: d, label: "" }))].map(o => {
                  const on = (ed.days || []).includes(o.day);
                  return <button key={o.day} onClick={() => saveForm(ed.id, { days: on ? ed.days.filter(d => d !== o.day) : [...(ed.days || []), o.day].sort() })}
                    className={"text-xs px-2.5 py-1.5 rounded-lg border font-semibold " + (on ? "bg-violet-600 text-white border-violet-600" : "bg-white text-slate-600 border-slate-200")}>{on ? "✓ " : ""}{fbDayLabel(o.day, o.label)}</button>;
                })}
              </div>
              <div className="flex gap-2 items-center">
                <input type="date" value={otherDay} onChange={e => setOtherDay(e.target.value)} className={ic}/>
                <button disabled={!otherDay} onClick={() => { if (!(ed.days || []).includes(otherDay)) saveForm(ed.id, { days: [...(ed.days || []), otherDay].sort() }); setOtherDay(""); }}
                  className="text-xs bg-slate-100 text-slate-700 px-3 py-2 rounded-lg font-semibold disabled:opacity-40">+ Add date</button>
              </div>
            </div>)}
          <div className="text-xs font-semibold text-slate-500 pt-1">Questions</div>
          {(ed.questions || []).length === 0 && <p className="text-sm text-slate-400 italic">No questions yet.</p>}
          <div className="space-y-2">
            {(ed.questions || []).map((q, i, qs) => (
              <div key={q.id} className="flex items-center gap-2 border border-slate-200 rounded-xl px-3 py-2">
                <span className="text-xs font-bold text-slate-400 w-5">{i + 1}.</span>
                {qEdit === q.id
                  ? <input value={qText} onChange={e => setQText(e.target.value)} autoFocus className={ic + " flex-1 min-w-0"}
                      onKeyDown={e => { if (e.key === "Enter" && qText.trim()) { saveForm(ed.id, { questions: qs.map(x => x.id === q.id ? { ...x, text: qText.trim() } : x) }, "Question updated"); setQEdit(null); } }}/>
                  : <span className="flex-1 min-w-0 text-sm text-slate-800">{q.text}</span>}
                {qEdit === q.id
                  ? <><button onClick={() => { if (!qText.trim()) return; saveForm(ed.id, { questions: qs.map(x => x.id === q.id ? { ...x, text: qText.trim() } : x) }, "Question updated"); setQEdit(null); }} className="text-xs bg-indigo-600 text-white px-2.5 py-1.5 rounded-lg font-bold">Save</button>
                      <button onClick={() => setQEdit(null)} className="text-xs text-slate-500 px-1.5">Cancel</button></>
                  : <span className="flex gap-1 flex-shrink-0">
                      <button onClick={() => { const a = [...qs]; [a[i - 1], a[i]] = [a[i], a[i - 1]]; saveForm(ed.id, { questions: a }); }} disabled={i === 0} aria-label="Move up" className="w-7 h-7 rounded-lg bg-slate-100 text-slate-500 disabled:opacity-30">↑</button>
                      <button onClick={() => { const a = [...qs]; [a[i + 1], a[i]] = [a[i], a[i + 1]]; saveForm(ed.id, { questions: a }); }} disabled={i === qs.length - 1} aria-label="Move down" className="w-7 h-7 rounded-lg bg-slate-100 text-slate-500 disabled:opacity-30">↓</button>
                      <button onClick={() => { setQEdit(q.id); setQText(q.text); }} className="text-xs bg-slate-100 text-slate-600 px-2.5 rounded-lg font-semibold">Edit</button>
                      <button onClick={() => { if (window.confirm("Delete this question? Answers already given keep their scores.")) saveForm(ed.id, { questions: qs.filter(x => x.id !== q.id) }, "Question deleted"); }} className="text-xs bg-red-50 text-red-600 px-2.5 rounded-lg font-semibold">Delete</button>
                    </span>}
              </div>
            ))}
          </div>
          <div className="flex gap-2">
            <input value={text} onChange={e => setText(e.target.value)} placeholder="e.g. How was the pooja and the arrangements?" className={ic + " flex-1 min-w-0"}
              onKeyDown={e => { if (e.key === "Enter" && text.trim()) { saveForm(ed.id, { questions: [...(ed.questions || []), { id: uid(), text: text.trim() }] }, "Question added"); setText(""); } }}/>
            <button disabled={!text.trim()} onClick={() => { saveForm(ed.id, { questions: [...(ed.questions || []), { id: uid(), text: text.trim() }] }, "Question added"); setText(""); }}
              className="bg-indigo-600 text-white text-sm font-bold px-4 rounded-lg disabled:opacity-40">+ Add</button>
          </div>
          {forms.some(f => f.id !== ed.id && (f.questions || []).length) && (
            <select value="" onChange={e => { const src = forms.find(f => f.id === e.target.value); if (!src) return;
                saveForm(ed.id, { questions: [...(ed.questions || []), ...src.questions.map(q => ({ id: uid(), text: q.text }))] }, nOf(src.questions.length, "question", "questions") + " copied"); }}
              className={ic + " w-full bg-white text-slate-600"}>
              <option value="">⧉ Copy questions from another form…</option>
              {forms.filter(f => f.id !== ed.id && (f.questions || []).length).map(f => <option key={f.id} value={f.id}>{f.title} ({(f.questions || []).length})</option>)}
            </select>)}
          <p className="text-[11px] text-slate-400">Changes save as you go{ed.published ? " and apply straight away to the published form" : ""}.</p>
        </div>)}

      {/* ── Results ── */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-4">
        <div className="flex items-center gap-2 flex-wrap">
          <h2 className="text-lg font-bold text-slate-800 flex-1">📊 Results</h2>
          <select value={resForm} onChange={e => setResForm(e.target.value)} className={ic + " bg-white text-xs py-1.5"}>
            <option value="all">All forms</option>
            {Object.entries(formTitles).map(([id, t]) => <option key={id} value={id}>{t}</option>)}
          </select>
          <button onClick={load} className="text-xs text-indigo-600 font-semibold">↻ Refresh</button>
        </div>
        {loadErr && <p className="text-sm text-amber-700 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">{loadErr}</p>}
        {items && resItems.length === 0 && <p className="text-sm text-slate-400 italic">No feedback yet.</p>}
        {resItems.length > 0 && <>
          <div className="flex items-center gap-4 bg-amber-50 border border-amber-200 rounded-xl px-4 py-3">
            <div className="text-3xl font-extrabold text-amber-600 tabular-nums">{starsText(st.overall)}</div>
            <div className="flex-1 min-w-0"><Stars value={Math.round(st.overall)} size="text-xl"/>
              <div className="text-xs text-slate-600">Overall score out of 5 · {nOf(st.count, "response", "responses")}</div></div>
          </div>
          <div className="space-y-2">
            {st.list.map(q => (
              <div key={q.qid}>
                <div className="flex items-baseline gap-2 text-sm"><span className="flex-1 min-w-0 text-slate-700">{q.text}</span>
                  <b className="tabular-nums text-slate-900">{starsText(q.avg)}</b><span className="text-xs text-slate-400">({q.n})</span></div>
                <div className="h-2 bg-slate-100 rounded-full mt-1 overflow-hidden"><div className="h-full bg-amber-400 rounded-full" style={{ width: (q.avg / 5 * 100) + "%" }}/></div>
              </div>
            ))}
          </div>
          <div>
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">By rota day</h3>
            <div className="divide-y divide-slate-100 border border-slate-100 rounded-xl">
              {byDay.map(g => (
                <div key={g.day} className="flex items-center gap-2 px-3 py-2 text-sm">
                  <span className="flex-1 min-w-0 truncate text-slate-700">{fmtDay(g.day)}{g.occasion ? " — " + g.occasion : ""}</span>
                  <span className="text-xs text-slate-400">{nOf(g.items.length, "response", "responses")}</span>
                  <b className="tabular-nums text-amber-600 w-14 text-right whitespace-nowrap">★ {starsText(g.score)}</b>
                </div>))}
            </div>
          </div>
          <div>
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Responses</h3>
            <div className="space-y-2">
              {shown.map(it => (
                <div key={it.id} className="border border-slate-200 rounded-xl p-3 text-sm space-y-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <b className="text-slate-800">{it.anonymous ? "🕶️ Anonymous" : "👤 " + (it.name || "—")}</b>
                    <span className="text-xs text-slate-500 flex-1">{fmtDay(it.day)}{it.occasion ? " — " + it.occasion : ""} · {formTitles[formOf(it)]}</span>
                    <b className="text-amber-600 tabular-nums">★ {starsText(feedbackStats([it], allQs).overall)}</b>
                    <button onClick={() => removeAnswer(it.id)} className="text-xs text-red-500 font-semibold">Delete</button>
                  </div>
                  {(it.answers || []).map(a => (
                    <div key={a.qid} className="text-xs text-slate-600"><span className="text-amber-500">{"★".repeat(a.score)}<span className="text-slate-200">{"★".repeat(5 - a.score)}</span></span> {a.text}
                      {a.note && <div className="ml-4 italic text-slate-500">“{a.note}”</div>}</div>))}
                  {it.comment && <div className="text-xs text-slate-700 bg-slate-50 rounded-lg px-2 py-1.5">💬 {it.comment}</div>}
                </div>))}
            </div>
            {resItems.length > 10 && <button onClick={() => setShowAll(!showAll)} className="mt-2 text-xs text-indigo-600 font-semibold">{showAll ? "Show fewer" : "Show all " + resItems.length}</button>}
          </div>
        </>}
      </div>
    </div>
  );
}
