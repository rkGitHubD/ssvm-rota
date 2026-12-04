# Feedback forms: one kind only — every published form is offered for every
# finished rota day (no standard/special split). Scores: each response's own
# average, then averaged over responses (all forms, weeks and people) for a
# period. Dashboard: a Feedback section with a period switch, the score, and
# how many rota weeks and people it covers. Edits tools/feedback.jsx, then puts
# it into Index.html.
import os, re, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
fj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.jsx")
t = open(fj, encoding="utf-8").read()
def fsub(old, new):
    global t
    assert t.count(old) == 1, "feedback.jsx: " + old[:90]
    t = t.replace(old, new)

fsub('''// Forms: app data "rota-fbquestions" = { forms:[{ id, title, kind:"standard"|"special",
//   days:["YYYY-MM-DD"] (special: the occasions it is for), questions:[{id,text}], published }] }.''',
'''// Forms: app data "rota-fbquestions" = { forms:[{ id, title, questions:[{id,text}], published }] }.
// Every published form is offered for every finished rota day.''')
fsub('''  : (fb.questions || []).length || fb.published ? [{ id:"standard", title:"Standard feedback", kind:"standard", days:[], questions: fb.questions || [], published: !!fb.published }] : [];''',
'''  : (fb.questions || []).length || fb.published ? [{ id:"standard", title:"Feedback", questions: fb.questions || [], published: !!fb.published }] : [];
// Forms as saved now: no type or linked days (earlier versions had them)
const fbClean = forms => forms.map(({ kind, days, ...f }) => f);''')
fsub('''const fbFormsFor = (forms, day) => forms.filter(f => f.published && (f.questions || []).length && (f.kind !== "special" || (f.days || []).includes(day)))
  .sort((a, b) => (a.kind === "special" ? 0 : 1) - (b.kind === "special" ? 0 : 1));''',
'''const fbFormsFor = (forms, day) => forms.filter(f => f.published && (f.questions || []).length);''')

# overall = mean of each response's own average; plus people / rota days
fsub('''  const overall = list.length ? list.reduce((t, q) => t + q.avg, 0) / list.length : 0;
  return { list, overall, count: (items || []).length };
}''', '''  const resp = (items || []).map(it => { const sc = (it.answers || []).map(a => Number(a.score) || 0); return sc.length ? sc.reduce((a, b) => a + b, 0) / sc.length : null; }).filter(v => v != null);
  const overall = resp.length ? resp.reduce((a, b) => a + b, 0) / resp.length : 0;
  const named = new Set((items || []).filter(it => !it.anonymous && it.name).map(it => it.name.trim().toLowerCase()));
  const anon = (items || []).filter(it => it.anonymous || !it.name).length;
  const days = new Set((items || []).map(it => it.day)).size;
  return { list, overall, count: (items || []).length, people: named.size, anon, days };
}
// Period filter: answers for rota days in the last N months ("all" = everything)
const FB_PERIODS = [["1", "1 month"], ["3", "3 months"], ["12", "12 months"], ["all", "All"]];
const fbInPeriod = (items, period) => {
  if (period === "all") return items || [];
  const from = new Date(); from.setMonth(from.getMonth() - Number(period)); const f = localDay(from);
  return (items || []).filter(it => it.day >= f);
};
const fbWho = st => nOf(st.people, "person", "people") + (st.anon ? " + " + st.anon + " anonymous" : "");''')

# Member: plain form choice
fsub('''                    className={"px-3 py-1.5 rounded-lg text-xs font-semibold border " + (form && form.id === f.id ? (f.kind === "special" ? "bg-violet-600 text-white border-violet-600" : "bg-indigo-600 text-white border-indigo-600") : "bg-white text-slate-600 border-slate-200")}>
                    {f.kind === "special" ? "⭐ " : ""}{f.title}</button>))}''',
'''                    className={"px-3 py-1.5 rounded-lg text-xs font-semibold border " + (form && form.id === f.id ? "bg-indigo-600 text-white border-indigo-600" : "bg-white text-slate-600 border-slate-200")}>
                    {f.title}</button>))}''')
fsub('''            {avail.length === 1 && form.kind === "special" && <div className="text-xs font-bold text-violet-700">⭐ {form.title}</div>}''',
     '''            {avail.length === 1 && forms.filter(f => f.published).length > 1 && <div className="text-xs font-bold text-indigo-700">{form.title}</div>}''')

# Admin: one "New form", no type / occasions
fsub('''  const newForm = kind => {
    const f = { id: uid(), title: kind === "special" ? "Special occasion feedback" : "Standard feedback", kind, days: [], questions: [], published: false };
    saveForms([...forms, f]); setEditId(f.id);
  };''', '''  const newForm = () => {
    const f = { id: uid(), title: "Feedback form " + (forms.length + 1), questions: [], published: false };
    saveForms([...fbClean(forms), f]); setEditId(f.id);
  };
  // Tidy forms saved by the earlier version (type / linked days) once
  useEffect(() => { if (forms.some(f => "kind" in f || "days" in f) || (fb && !Array.isArray(fb.forms) && forms.length)) upFb({ forms: fbClean(forms) }); }, []);''')
fsub('''    if (on && f.kind === "special" && !(f.days || []).length) { showToast("Choose the occasion this form is for", "error"); return; }
''', '')
fsub('''  const saveForms = (next, msg) => { upFb({ forms: next }); if (msg) showToast(msg); };''',
     '''  const saveForms = (next, msg) => { upFb({ forms: fbClean(next) }); if (msg) showToast(msg); };''')
fsub('''          <button onClick={() => newForm("standard")} className="text-xs bg-indigo-600 text-white px-3 py-2 rounded-lg font-bold">+ Standard form</button>
          <button onClick={() => newForm("special")} className="text-xs bg-violet-600 text-white px-3 py-2 rounded-lg font-bold">+ Special occasion form</button>''',
'''          <button onClick={newForm} className="text-xs bg-indigo-600 text-white px-3 py-2 rounded-lg font-bold">+ New form</button>''')
fsub('''<p className="text-xs text-slate-500">A <b>standard</b> form is offered for every finished rota day. A <b>special occasion</b> form is offered only for the occasions you link it to — members can give both on those days. Only published forms are shown to members.</p>
        {forms.length === 0 && <p className="text-sm text-slate-400 italic">No forms yet — start with a standard form.</p>}''',
'''<p className="text-xs text-slate-500">Create as many forms as you like — e.g. one for a regular week and one for a special occasion. Every <b>published</b> form is offered to members for each finished rota day; they choose the form, rate each question 1–5 and can give more than one form for the same day.</p>
        {forms.length === 0 && <p className="text-sm text-slate-400 italic">No forms yet — press "+ New form".</p>}''')
fsub('''                  <span className="text-lg">{f.kind === "special" ? "⭐" : "📋"}</span>''', '''                  <span className="text-lg">📋</span>''')
fsub('''{f.kind === "special" ? "Special occasion" : "Standard · every rota day"} · {nOf((f.questions || []).length, "question", "questions")}''',
     '''{nOf((f.questions || []).length, "question", "questions")}''')
t = re.sub(r'\n                    \{f\.kind === "special" && <div className="text-xs text-violet-700 mt-0\.5">.*?</div>\}', '', t, count=1)
a = t.index('''          <div className="flex bg-slate-100 rounded-xl p-1 gap-1">
            {[["standard", "📋 Standard — every rota day"]''')
b = t.index('''          <div className="text-xs font-semibold text-slate-500 pt-1">Questions</div>''')
t = t[:a] + t[b:]
assert 'f.kind' not in t and 'ed.kind' not in t, "kind left"

# Results: period switch
fsub('''  const [resForm, setResForm] = useState("all");''', '''  const [resForm, setResForm] = useState("all");
  const [period, setPeriod] = useState("3");''')
fsub('''  const resItems = (items || []).filter(it => resForm === "all" || formOf(it) === resForm);''',
     '''  const resItems = fbInPeriod(items, period).filter(it => resForm === "all" || formOf(it) === resForm);''')
fsub('''          <select value={resForm} onChange={e => setResForm(e.target.value)} className={ic + " bg-white text-xs py-1.5"}>''',
     '''          <select value={period} onChange={e => setPeriod(e.target.value)} className={ic + " bg-white text-xs py-1.5"}>
            {FB_PERIODS.map(([k, l]) => <option key={k} value={k}>{k === "all" ? "All time" : "Last " + l}</option>)}
          </select>
          <select value={resForm} onChange={e => setResForm(e.target.value)} className={ic + " bg-white text-xs py-1.5"}>''')
fsub('''              <div className="text-xs text-slate-600">Overall score out of 5 · {nOf(st.count, "response", "responses")}</div></div>''',
     '''              <div className="text-xs text-slate-600">Overall score out of 5 · {nOf(st.count, "response", "responses")} · {nOf(st.days, "rota week", "rota weeks")} · {fbWho(st)}</div></div>''')
open(fj, "w", encoding="utf-8").write(t)

s = open(p, encoding="utf-8").read()
def sub(old, new):
    global s
    assert s.count(old) == 1, "Index: " + old[:90]
    s = s.replace(old, new)
a = s.index("// ─── Feedback ──"); b = s.index("// ─── Supabase DB helper")
s = s[:a] + t + "\n" + s[b:]
# Dashboard: remove the tile, add a Feedback section
a = s.index('''          {(fbItems || fbForms(fbQuestions).some(f => f.published)) && (() => {''')
b = s.index("})()}\n", a) + len("})()}\n")
s = s[:a] + s[b:]
sub('''  const [fbItems, setFbItems] = useState(null);''', '''  const [fbItems, setFbItems] = useState(null);
  const [fbPeriod, setFbPeriod] = useState("3");''')
sub('''      {/* ── Unfilled weeks ── */}''', '''      {/* ── Feedback ── */}
      {(fbItems && fbItems.length > 0 || fbForms(fbQuestions).some(f => f.published)) && (() => {
        const st = feedbackStats(fbInPeriod(fbItems, fbPeriod), fbForms(fbQuestions).flatMap(f => f.questions || []));
        const open = fbForms(fbQuestions).filter(f => f.published).length;
        return (
          <DashSection title="Feedback" right={
            <div className="flex bg-slate-100 rounded-lg p-0.5 gap-0.5">
              {FB_PERIODS.map(([k, l]) => (
                <button key={k} onClick={()=>setFbPeriod(k)} className={"px-2 py-1 rounded-md text-[11px] font-semibold whitespace-nowrap " + (fbPeriod===k ? "bg-white text-indigo-700 shadow-sm" : "text-slate-500")}>{l}</button>
              ))}
            </div>}>
            <button onClick={()=>openMD("feedback")} className="w-full text-left bg-white rounded-2xl border border-slate-200 shadow-sm p-4 flex items-center gap-4 hover:border-indigo-300">
              <div className={"text-3xl md:text-4xl font-extrabold tabular-nums " + (!st.count ? "text-slate-300" : st.overall >= 4 ? "text-emerald-600" : st.overall >= 3 ? "text-amber-600" : "text-red-600")}>{st.count ? st.overall.toFixed(1) : "—"}</div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2"><Stars value={Math.round(st.overall)} size="text-lg"/><span className="text-xs text-slate-400">out of 5</span></div>
                <div className="text-sm text-slate-700 mt-0.5">{st.count
                  ? <>{nOf(st.count, "response", "responses")} for <b>{nOf(st.days, "rota week", "rota weeks")}</b> from <b>{fbWho(st)}</b></>
                  : "No feedback in this period yet"}</div>
                <div className="text-xs text-slate-400">{FB_PERIODS.find(x => x[0] === fbPeriod)[0] === "all" ? "All time" : "Last " + FB_PERIODS.find(x => x[0] === fbPeriod)[1]} · all forms · {nOf(open, "form open", "forms open")}</div>
              </div>
              <span className="text-slate-300 text-lg flex-shrink-0">›</span>
            </button>
          </DashSection>
        );
      })()}

      {/* ── Unfilled weeks ── */}''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
