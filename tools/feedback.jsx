// ─── Feedback ────────────────────────────────────────────────────────────────
// Questions: app data "rota-fbquestions" = { questions:[{id,text}], published, publishedAt }.
// Answers are kept on the server (supabase/feedback.sql), not in app data:
// rota_feedback_submit / rota_feedback_mine for members, rota_feedback_list /
// rota_feedback_delete for admins. Anonymous answers carry no name or id.
const FB_BLANK = { questions: [], published: false };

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

// Finished rota days (Sundays and special occasions) of the last 120 days, newest first, closed days left out
function feedbackDays(specials, itineraries) {
  const today = localDay(new Date());
  const from = new Date(); from.setDate(from.getDate() - 120); const fromDay = localDay(from);
  const y = new Date().getFullYear();
  return rotaDayRows(y - 1, y, specials).filter(r => r.day < today && r.day >= fromDay && !closedOn(itineraries, r.day)).reverse()
    .map(r => ({ day: r.day, occasion: r.occasions.join(" & "),
      label: new Date(r.day + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }) + (r.occasions.length ? " — " + r.occasions.join(" & ") : "") }));
}

// ── Members: Feedback tab ──
function VolunteerFeedback({ fb = FB_BLANK, specials = [], itineraries = [], showToast }) {
  const qs = (fb && fb.questions) || [];
  const open = !!(fb && fb.published && qs.length);
  const [mine, setMine] = useState([]);
  const [day, setDay] = useState("");
  const [scores, setScores] = useState({});
  const [notes, setNotes] = useState({});
  const [noteOpen, setNoteOpen] = useState({});
  const [comment, setComment] = useState("");
  const [anon, setAnon] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  useEffect(() => {
    if (!isConfigured() || !DB.token) return;
    DB.rpc("rota_feedback_mine", { p_token: DB.token }).then(r => { if (r && r.days) setMine(r.days); }).catch(() => {});
  }, []);
  const days = feedbackDays(specials, itineraries).filter(d => !mine.includes(d.day));
  const missing = qs.filter(q => !scores[q.id]).length;
  const submit = async () => {
    if (!day) { setErr("Choose the rota day you are giving feedback for"); return; }
    if (missing) { setErr("Please give 1 to 5 stars for every question"); return; }
    setBusy(true); setErr("");
    const d = days.find(x => x.day === day) || {};
    try {
      const res = await DB.rpc("rota_feedback_submit", { p_token: DB.token, p_entry: {
        day, occasion: d.occasion || "", anonymous: anon, comment,
        answers: qs.map(q => ({ qid: q.id, score: scores[q.id], note: notes[q.id] || "" })) } });
      if (res && res.ok) {
        showToast("Thank you — your feedback has been sent" + (anon ? " anonymously" : ""));
        setMine([...mine, day]); setDay(""); setScores({}); setNotes({}); setNoteOpen({}); setComment(""); setAnon(false);
      } else setErr((res && res.error) || "Couldn't send your feedback");
    } catch (e) {
      setErr(/404|rota_feedback/.test(e.message || "") ? "Feedback isn't switched on yet — please ask the admin" : "Couldn't reach the server — check the connection");
    }
    setBusy(false);
  };
  return (
    <div className="space-y-3 max-w-2xl">
      <Fold icon="⭐" title="Share your feedback">
        {!open ? <p className="text-sm text-slate-500">There's no feedback form open at the moment.</p>
        : days.length === 0 ? <p className="text-sm text-slate-500">Thank you — you've given feedback for every recent rota day.</p>
        : <>
          <p className="text-xs text-slate-500">Tell the SSVM committee how a finished rota day or special occasion went. Rate each question from 1 to 5 stars; notes are optional.</p>
          <label className="block text-xs font-semibold text-slate-600">Rota day or special occasion *
            <select value={day} onChange={e => setDay(e.target.value)}
              className="mt-1 w-full border border-slate-200 rounded-lg px-3 py-2.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300">
              <option value="">Choose a day…</option>
              {days.map(d => <option key={d.day} value={d.day}>{d.label}</option>)}
            </select></label>
          <div className="space-y-2">
            {qs.map((q, i) => (
              <div key={q.id} className="border border-slate-200 rounded-xl p-3">
                <div className="text-sm font-semibold text-slate-800">{i + 1}. {q.text}</div>
                <div className="flex items-center justify-between gap-2 mt-1.5 flex-wrap">
                  <Stars value={scores[q.id] || 0} onChange={n => setScores({ ...scores, [q.id]: n })}/>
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
          {anon && <p className="text-[11px] text-slate-400 -mt-1">Your name isn't saved with the answers. The app only remembers that you've given feedback for this day, so it isn't asked twice.</p>}
          {err && <div className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
          <button onClick={submit} disabled={busy} className="w-full bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl py-2.5 text-sm font-bold disabled:opacity-60">
            {busy ? "Sending…" : "Submit feedback"}</button>
        </>}
      </Fold>
    </div>
  );
}

// ── Master Data → Feedback: questions (add/edit/delete/reorder, publish) and results ──
function MDFeedback({ fb = FB_BLANK, upFb, showToast }) {
  const data = fb && fb.questions ? fb : FB_BLANK;
  const qs = data.questions;
  const [text, setText] = useState("");
  const [editId, setEditId] = useState(null);
  const [editText, setEditText] = useState("");
  const [items, setItems] = useState(null);
  const [loadErr, setLoadErr] = useState("");
  const [showAll, setShowAll] = useState(false);
  const save = (next, msg) => { upFb({ ...data, ...next }); if (msg) showToast(msg); };
  const load = () => {
    if (!isConfigured() || !DB.token) return;
    DB.rpc("rota_feedback_list", { p_token: DB.token })
      .then(r => { if (r && r.items) { setItems(r.items); setLoadErr(""); } else setLoadErr((r && r.error) || ""); })
      .catch(e => setLoadErr(/404|rota_feedback/.test(e.message || "") ? "Run supabase/feedback.sql to collect answers" : "Couldn't load the answers"));
  };
  useEffect(load, []);
  const add = () => { const t = text.trim(); if (!t) return; save({ questions: [...qs, { id: uid(), text: t }] }, "Question added"); setText(""); };
  const move = (i, d) => { const a = [...qs]; const j = i + d; if (j < 0 || j >= a.length) return; [a[i], a[j]] = [a[j], a[i]]; save({ questions: a }); };
  const del = id => { if (window.confirm("Delete this question? Answers already given keep their scores.")) save({ questions: qs.filter(q => q.id !== id) }, "Question deleted"); };
  const publish = on => { if (on && !qs.length) { showToast("Add a question first", "error"); return; }
    save({ published: on, publishedAt: on ? new Date().toISOString() : data.publishedAt }, on ? "Published — members can now give feedback" : "Unpublished — the form is closed"); };
  const removeAnswer = async id => {
    if (!window.confirm("Delete this feedback?")) return;
    const r = await DB.rpc("rota_feedback_delete", { p_token: DB.token, p_id: id }).catch(() => null);
    if (r && r.ok) { setItems(items.filter(x => x.id !== id)); showToast("Feedback deleted"); } else showToast("Couldn't delete", "error");
  };
  const st = feedbackStats(items || [], qs);
  const byDay = Object.values((items || []).reduce((m, it) => {
    const g = m[it.day] || (m[it.day] = { day: it.day, occasion: it.occasion, items: [] }); g.items.push(it); return m; }, {}))
    .map(g => ({ ...g, score: feedbackStats(g.items, qs).overall })).sort((a, b) => a.day < b.day ? 1 : -1);
  const fmtDay = d => new Date(d + "T12:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric" });
  const ic = "border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const shown = showAll ? (items || []) : (items || []).slice(0, 10);
  return (
    <div className="space-y-5 max-w-4xl">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">
        <div className="flex items-center gap-3 flex-wrap">
          <h2 className="text-lg font-bold text-slate-800 flex-1">⭐ Feedback questions</h2>
          <span className={"text-xs font-bold px-2.5 py-1 rounded-full " + (data.published ? "bg-emerald-100 text-emerald-700" : "bg-slate-100 text-slate-500")}>{data.published ? "● Published" : "Draft — not visible"}</span>
          <button onClick={() => publish(!data.published)}
            className={"text-sm font-bold px-4 py-2 rounded-lg " + (data.published ? "bg-slate-100 text-slate-700 hover:bg-slate-200" : "bg-emerald-600 text-white hover:bg-emerald-700")}>
            {data.published ? "Unpublish" : "Publish"}</button>
        </div>
        <p className="text-xs text-slate-500">Members answer each question with 1 to 5 stars for a finished rota day or special occasion, with or without their name. Changes to questions apply straight away{data.published ? " to the published form" : ""}.</p>
        {qs.length === 0 && <p className="text-sm text-slate-400 italic">No questions yet — add the first one below.</p>}
        <div className="space-y-2">
          {qs.map((q, i) => (
            <div key={q.id} className="flex items-center gap-2 border border-slate-200 rounded-xl px-3 py-2">
              <span className="text-xs font-bold text-slate-400 w-5">{i + 1}.</span>
              {editId === q.id
                ? <input value={editText} onChange={e => setEditText(e.target.value)} autoFocus className={ic + " flex-1 min-w-0"}
                    onKeyDown={e => { if (e.key === "Enter" && editText.trim()) { save({ questions: qs.map(x => x.id === q.id ? { ...x, text: editText.trim() } : x) }, "Question updated"); setEditId(null); } }}/>
                : <span className="flex-1 min-w-0 text-sm text-slate-800">{q.text}</span>}
              {editId === q.id
                ? <><button onClick={() => { if (!editText.trim()) return; save({ questions: qs.map(x => x.id === q.id ? { ...x, text: editText.trim() } : x) }, "Question updated"); setEditId(null); }} className="text-xs bg-indigo-600 text-white px-2.5 py-1.5 rounded-lg font-bold">Save</button>
                    <button onClick={() => setEditId(null)} className="text-xs text-slate-500 px-1.5">Cancel</button></>
                : <span className="flex gap-1 flex-shrink-0">
                    <button onClick={() => move(i, -1)} disabled={i === 0} aria-label="Move up" className="w-7 h-7 rounded-lg bg-slate-100 text-slate-500 disabled:opacity-30">↑</button>
                    <button onClick={() => move(i, 1)} disabled={i === qs.length - 1} aria-label="Move down" className="w-7 h-7 rounded-lg bg-slate-100 text-slate-500 disabled:opacity-30">↓</button>
                    <button onClick={() => { setEditId(q.id); setEditText(q.text); }} className="text-xs bg-slate-100 text-slate-600 px-2.5 rounded-lg font-semibold">Edit</button>
                    <button onClick={() => del(q.id)} className="text-xs bg-red-50 text-red-600 px-2.5 rounded-lg font-semibold">Delete</button>
                  </span>}
            </div>
          ))}
        </div>
        <div className="flex gap-2">
          <input value={text} onChange={e => setText(e.target.value)} onKeyDown={e => { if (e.key === "Enter") add(); }}
            placeholder="e.g. How was the pooja and the arrangements?" className={ic + " flex-1 min-w-0"}/>
          <button onClick={add} disabled={!text.trim()} className="bg-indigo-600 text-white text-sm font-bold px-4 rounded-lg disabled:opacity-40">+ Add</button>
        </div>
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-4">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-bold text-slate-800 flex-1">📊 Results</h2>
          <button onClick={load} className="text-xs text-indigo-600 font-semibold">↻ Refresh</button>
        </div>
        {loadErr && <p className="text-sm text-amber-700 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">{loadErr}</p>}
        {items && items.length === 0 && <p className="text-sm text-slate-400 italic">No feedback yet.</p>}
        {items && items.length > 0 && <>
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
                    <span className="text-xs text-slate-500 flex-1">{fmtDay(it.day)}{it.occasion ? " — " + it.occasion : ""}</span>
                    <b className="text-amber-600 tabular-nums">★ {starsText(feedbackStats([it], qs).overall)}</b>
                    <button onClick={() => removeAnswer(it.id)} className="text-xs text-red-500 font-semibold">Delete</button>
                  </div>
                  {(it.answers || []).map(a => (
                    <div key={a.qid} className="text-xs text-slate-600"><span className="text-amber-500">{"★".repeat(a.score)}<span className="text-slate-200">{"★".repeat(5 - a.score)}</span></span> {a.text}
                      {a.note && <div className="ml-4 italic text-slate-500">“{a.note}”</div>}</div>))}
                  {it.comment && <div className="text-xs text-slate-700 bg-slate-50 rounded-lg px-2 py-1.5">💬 {it.comment}</div>}
                </div>))}
            </div>
            {(items || []).length > 10 && <button onClick={() => setShowAll(!showAll)} className="mt-2 text-xs text-indigo-600 font-semibold">{showAll ? "Show fewer" : "Show all " + items.length}</button>}
          </div>
        </>}
      </div>
    </div>
  );
}
