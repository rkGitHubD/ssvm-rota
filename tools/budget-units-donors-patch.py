# 1) Budget lines: "Pooja items" kind (£ per week); every line can be priced per
#    week / month / quarter / half-year / year / item / hour / function (l.unit).
# 2) Yearly budgets: a period switch — Year · Half-year · Quarter · Month · Week —
#    showing each line's cost and the total for that period (yearly cost ÷ 1/2/4/12/52).
# 3) Donors: app data "rota-donors" = [{ id, name, contact?, email?, gothram?, nakshatram? }].
#    The sponsorship form suggests known donors (and fills their details); a new
#    name is added to the list when the sponsorship is saved. Sponsorships screen
#    has a Donors list to add / remove names.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)

# ── 1) units ──
sub('''  { cat:"Other",            unit:"items",     rate:"£ each" },
];''', '''  { cat:"Other",            unit:"items",     rate:"£ each" },
  { cat:"Pooja items",      unit:"weeks",     rate:"£ per week" },
];
// A line can be priced per any of these; the line's own unit wins over its kind's
const LINE_UNITS = ["weeks", "months", "quarters", "half-years", "years", "items", "hours", "functions"];
const lineKind = l => { const k = BUDGET_LINE_KINDS.find(x => x.cat === l.cat) || BUDGET_LINE_KINDS[3];
  const u = l.unit && LINE_UNITS.includes(l.unit) ? l.unit : k.unit;
  return { ...k, unit: u, rate: u === "items" ? "£ each" : "£ per " + u.replace(/s$/, "") }; };
// Yearly cost split into periods
const BUDGET_PERIODS = [["year", "Year", 1], ["half", "Half-year", 2], ["quarter", "Quarter", 4], ["month", "Month", 12], ["week", "Week", 52]];''')
sub('''          const k = BUDGET_LINE_KINDS.find(x => x.cat === l.cat) || BUDGET_LINE_KINDS[3];
          return (
            <div key={l.id} className="grid grid-cols-12 gap-1.5 items-end">''', '''          const k = lineKind(l);
          return (
            <div key={l.id} className="grid grid-cols-12 gap-1.5 items-end">''')
sub('''<label className={lbl + " col-span-4 sm:col-span-2"}>{k.unit.charAt(0).toUpperCase() + k.unit.slice(1)}<input type="number" min="0" step="any" value={l.qty} onChange={e=>setLine(l.id, "qty", e.target.value)} className={ic}/></label>''',
    '''<label className={lbl + " col-span-4 sm:col-span-2"}><select value={k.unit} onChange={e=>setLine(l.id, "unit", e.target.value)} className="text-xs font-semibold text-slate-600 bg-transparent -ml-1">{LINE_UNITS.map(u => <option key={u} value={u}>{u.charAt(0).toUpperCase() + u.slice(1)}</option>)}</select><input type="number" min="0" step="any" value={l.qty} onChange={e=>setLine(l.id, "qty", e.target.value)} className={ic}/></label>''')
_d = s.index("const lineKind = l =>"); _e = s.index("\n", _d)   # leave lineKind's own lookup alone
s, _keep = s[:_d] + "\x00LK\x00" + s[_e:], s[_d:_e]
n = s.count('''const k = BUDGET_LINE_KINDS.find(x => x.cat === l.cat) || BUDGET_LINE_KINDS[3];''')
s = s.replace('''const k = BUDGET_LINE_KINDS.find(x => x.cat === l.cat) || BUDGET_LINE_KINDS[3];''', '''const k = lineKind(l);''')
s = s.replace("\x00LK\x00", _keep)
print("display sites using lineKind:", n)

# ── 2) period switch on yearly budgets ──
sub('''  const [copyOpen, setCopyOpen] = useState(false);''', '''  const [copyOpen, setCopyOpen] = useState(false);
  const [per, setPer] = useState("year");
  const perDiv = (BUDGET_PERIODS.find(x => x[0] === per) || BUDGET_PERIODS[0])[2];
  const perName = (BUDGET_PERIODS.find(x => x[0] === per) || BUDGET_PERIODS[0])[1].toLowerCase();''')
sub('''                  <span className="ml-auto text-xs text-slate-500">{gbp2(g)} of {gbp2(c)}</span>''',
    '''                  {b.kind === "yearly" && per !== "year" && <span className="text-xs font-semibold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-full">≈ {gbp2(c / perDiv)} a {perName}</span>}
                  <span className="ml-auto text-xs text-slate-500">{gbp2(g)} of {gbp2(c)}</span>''')
sub('''<th className="text-left py-1">Cost</th><th className="text-right">Qty × rate</th><th className="text-right">£</th><th className="text-right">Funded</th></tr></thead>''',
    '''<th className="text-left py-1">Cost</th><th className="text-right">Qty × rate</th><th className="text-right">£</th>{b.kind === "yearly" && per !== "year" && <th className="text-right text-indigo-700">a {perName}</th>}<th className="text-right">Funded</th></tr></thead>''')
sub('''<td className="text-right font-semibold">{gbp2(lc)}</td>
                          <td className="text-right whitespace-nowrap"><div className="font-semibold">{gbp2(lg)}</div>''',
    '''<td className="text-right font-semibold">{gbp2(lc)}</td>{b.kind === "yearly" && per !== "year" && <td className="text-right text-indigo-700 font-semibold">{gbp2(lc / perDiv)}</td>}
                          <td className="text-right whitespace-nowrap"><div className="font-semibold">{gbp2(lg)}</div>''')
sub('''return wh > 0 ? <tr className="text-slate-500"><td className="py-1 italic" colSpan="3">Towards the whole budget</td>''',
    '''return wh > 0 ? <tr className="text-slate-500"><td className="py-1 italic" colSpan={b.kind === "yearly" && per !== "year" ? 4 : 3}>Towards the whole budget</td>''')
# the switch, above the list when any yearly budget is shown
sub('''        <div className="divide-y divide-slate-100">
          {list.map(b => {
            const c = budgetCost(b), fd = funding[b.id]''', '''        {list.some(b => b.kind === "yearly") && (
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-xs font-semibold text-slate-500">Show costs per</span>
            <div className="flex bg-slate-100 rounded-lg p-0.5 gap-0.5">
              {BUDGET_PERIODS.map(([k, l]) => <button key={k} onClick={()=>setPer(k)} className={"px-2.5 py-1 rounded-md text-xs font-semibold " + (per === k ? "bg-white text-indigo-700 shadow-sm" : "text-slate-500")}>{l}</button>)}
            </div>
            {per !== "year" && <span className="text-xs text-slate-500">Yearly budget ≈ <b className="text-indigo-700">{gbp2(list.filter(b => b.kind === "yearly").reduce((t, b) => t + budgetCost(b), 0) / perDiv)}</b> a {perName}</span>}
          </div>)}
        <div className="divide-y divide-slate-100">
          {list.map(b => {
            const c = budgetCost(b), fd = funding[b.id]''')

# ── 3) donors ──
sub('''  const [fbQuestions,   setFbQuestions]   = useState(FB_BLANK);''', '''  const [fbQuestions,   setFbQuestions]   = useState(FB_BLANK);
  const [donors,        setDonors]        = useState([]);''')
sub('''  const upFbQuestions  = v => { setFbQuestions(v);  DB.set("rota-fbquestions",  v); };''', '''  const upFbQuestions  = v => { setFbQuestions(v);  DB.set("rota-fbquestions",  v); };
  const upDonors       = v => { setDonors(v);       DB.set("rota-donors",       v); };''')
sub('''    setFbQuestions(LS.get("rota-fbquestions", FB_BLANK));''', '''    setFbQuestions(LS.get("rota-fbquestions", FB_BLANK));
    setDonors(LS.get("rota-donors", []));''')
sub('''        setFbQuestions(g("rota-fbquestions", FB_BLANK));''', '''        setFbQuestions(g("rota-fbquestions", FB_BLANK));
        setDonors(g("rota-donors", []));''')
sub('''"rota-fbquestions":setFbQuestions };''', '''"rota-fbquestions":setFbQuestions, "rota-donors":setDonors };''')
sub('''prasadham,priests,hundi,budgets,fbQuestions}}/>}''', '''prasadham,priests,hundi,budgets,fbQuestions,donors}}/>}''')
sub('''    "rota-fbquestions":  allData.fbQuestions,''', '''    "rota-fbquestions":  allData.fbQuestions,
    "rota-donors":       allData.donors,''')
a = s.index('{subTab==="Master Data"  && <MasterData '); b = s.index("/>}", a)
s = s[:a] + s[a:b] + " donors={donors} upDonors={upDonors}" + s[b:]
sub('''budgets=[], upBudgets, fbQuestions, upFbQuestions })''', '''budgets=[], upBudgets, fbQuestions, upFbQuestions, donors=[], upDonors })''')
sub('''section==="sponsorships" && <MDSponsorships sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast} sevas={sevas} budgets={budgets} config={config}/>''',
    '''section==="sponsorships" && <MDSponsorships sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast} sevas={sevas} budgets={budgets} config={config} donors={donors} upDonors={upDonors}/>''')
sub('''function MDSponsorships({ sponsorships=[], upSponsorships, showToast, sevas=[], budgets=[], config={} }) {''',
    '''function MDSponsorships({ sponsorships=[], upSponsorships, showToast, sevas=[], budgets=[], config={}, donors=[], upDonors=()=>{} }) {
  // Known donors: the donor list plus anyone already on a sponsorship
  const donorKey = n => (n || "").trim().toLowerCase();
  const knownDonors = (() => { const m = {};
    donors.forEach(d => { if (d.name) m[donorKey(d.name)] = d; });
    sponsorships.forEach(a => (a.donations || []).forEach(d => { const k = donorKey(d.donor); if (k && !m[k]) m[k] = { name: d.donor.trim(), contact: d.contact, email: d.email, gothram: d.gothram, nakshatram: d.nakshatram }; }));
    return Object.values(m).sort((x, y) => x.name.localeCompare(y.name)); })();
  const [donorOpen, setDonorOpen] = useState(false);
  const [newDonor, setNewDonor] = useState("");
  const addDonorName = n => { const t = (n || "").trim(); if (!t) return;
    if (donors.some(d => donorKey(d.name) === donorKey(t))) return showToast("Already in the list", "error");
    upDonors([...donors, { id: uid(), name: t }].sort((x, y) => x.name.localeCompare(y.name))); setNewDonor(""); showToast(t + " added"); };''')
sub('''    upSponsorships(list); setForm(null);
    showToast(rec.id ? "Sponsorship updated" : "Sponsorship added");''', '''    upSponsorships(list); setForm(null);
    // a new donor joins the donor list; known donors get any details that were missing
    const dk = donorKey(rec.donor), have = donors.find(d => donorKey(d.name) === dk);
    const det = { contact: rec.contact, email: rec.email, gothram: rec.gothram, nakshatram: rec.nakshatram };
    if (!have) upDonors([...donors, { id: uid(), name: rec.donor.trim(), ...Object.fromEntries(Object.entries(det).filter(([, v]) => v)) }].sort((x, y) => x.name.localeCompare(y.name)));
    else if (Object.entries(det).some(([k, v]) => v && !have[k])) upDonors(donors.map(d => d === have ? { ...d, ...Object.fromEntries(Object.entries(det).filter(([k, v]) => v && !d[k])) } : d));
    showToast(rec.id ? "Sponsorship updated" : "Sponsorship added");''')
sub('''<SponsorshipForm key={form.id || "new"} initial={form} items={items} sevas={sevas} budgets={budgets} onSave={saveRecord} onCancel={()=>setForm(null)} showToast={showToast}/>}''',
    '''<SponsorshipForm key={form.id || "new"} initial={form} items={items} sevas={sevas} budgets={budgets} donors={knownDonors} onSave={saveRecord} onCancel={()=>setForm(null)} showToast={showToast}/>}''')
sub('''function SponsorshipForm({ initial, items, sevas, budgets = [], onSave, onCancel, showToast }) {''',
    '''function SponsorshipForm({ initial, items, sevas, budgets = [], donors = [], onSave, onCancel, showToast }) {''')
sub('''      <label className={lbl}>Donor name *<input value={f.donor} onChange={e=>setF({...f,donor:e.target.value})} placeholder="e.g. Ravi family" className={ic}/></label>''',
'''      <label className={lbl}>Donor name *<input value={f.donor} list="sp-donors" autoComplete="off"
          onChange={e=>{ const v = e.target.value, d = donors.find(x => x.name.toLowerCase() === v.trim().toLowerCase());
            setF(d ? { ...f, donor:v, contact: f.contact || d.contact || "", email: f.email || d.email || "", gothram: f.gothram || d.gothram || "", nakshatram: f.nakshatram || d.nakshatram || "" } : { ...f, donor:v }); }}
          placeholder="Start typing — or a new name" className={ic}/>
        <datalist id="sp-donors">{donors.map(d => <option key={d.name} value={d.name}/>)}</datalist>
        {f.donor.trim() && !donors.some(x => x.name.toLowerCase() === f.donor.trim().toLowerCase()) && <span className="text-[11px] font-normal text-emerald-700">New donor — added to the list when saved</span>}</label>''')
# Donors panel on the Sponsorships screen, after the form card
sub('''      {/* All records */}''', '''      {/* Donor list */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm">
        <button onClick={()=>setDonorOpen(!donorOpen)} className="w-full flex items-center gap-2 p-4 text-left">
          <span className="text-lg">👥</span><span className="font-bold text-slate-800 text-sm flex-1">Donors</span>
          <span className="bg-slate-100 text-slate-600 text-xs font-semibold px-2 py-0.5 rounded-full">{knownDonors.length}</span>
          <span className={"text-xs font-bold px-3 py-1.5 rounded-lg " + (donorOpen ? "bg-slate-100 text-slate-600" : "bg-indigo-600 text-white")}>{donorOpen ? "Hide ▲" : "Show ▼"}</span>
        </button>
        {donorOpen && <div className="px-4 pb-4 space-y-2">
          <p className="text-xs text-slate-500">Suggested when you type a donor's name on a sponsorship. A new name is added automatically when its sponsorship is saved.</p>
          <div className="flex gap-2"><input value={newDonor} onChange={e=>setNewDonor(e.target.value)} onKeyDown={e=>{ if (e.key === "Enter") addDonorName(newDonor); }} placeholder="Add a donor's name" className={ic + " flex-1 min-w-0"}/>
            <button onClick={()=>addDonorName(newDonor)} disabled={!newDonor.trim()} className="bg-indigo-600 text-white text-xs font-bold px-3 rounded-lg disabled:opacity-40">+ Add</button></div>
          <div className="flex flex-wrap gap-1.5">
            {knownDonors.map(d => { const listed = donors.find(x => donorKey(x.name) === donorKey(d.name));
              return <span key={d.name} className="inline-flex items-center gap-1 bg-slate-50 border border-slate-200 rounded-full pl-2.5 pr-1 py-0.5 text-xs text-slate-700">{d.name}
                {listed && <button onClick={()=>{ if (window.confirm("Remove " + d.name + " from the donor list? Their sponsorships stay.")) upDonors(donors.filter(x => x !== listed)); }} aria-label={"Remove " + d.name} className="w-5 h-5 rounded-full text-slate-400 hover:bg-red-50 hover:text-red-500">×</button>}</span>; })}
          </div>
        </div>}
      </div>

      {/* All records */}''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
