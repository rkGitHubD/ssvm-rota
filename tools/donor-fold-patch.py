# Donors list folds: closed by default (title, search, filter only); a search or filter shows the matches;
# one match opens ready to edit; "Show all ▼" unfolds the full list.
import os
def run(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  const [showLoose, setShowLoose] = useState(false);''', '''  const [showLoose, setShowLoose] = useState(false);
  const [donorsOpen, setDonorsOpen] = useState(false);''')
    sub('''  const looseList = Object.values(loose)''', '''  const showing = donorsOpen || !!q.trim() || !!filter;
  // a search that finds one donor opens them, ready to edit
  const only = q.trim() && list.length === 1 ? list[0] : null;
  useEffect(() => { if (only && only.id && !(form && form.id === only.id)) { setForm({ ...blank, ...only, family: only.family || [] }); setDelId(false); } }, [only && only.id]);
  const looseList = Object.values(loose)''')
    # blank is defined after list in the component; move the effect's use safe by defining blank earlier
    sub('''  const blank = { name:"", contact:"", email:"", giftAid:false, gaHouse:"", gaPostcode:"", gothram:"", nakshatram:"", family:[], notes:"" };
  const open =''', '''  const open =''')
    sub('''  const [donorsOpen, setDonorsOpen] = useState(false);''', '''  const [donorsOpen, setDonorsOpen] = useState(false);
  const blank = { name:"", contact:"", email:"", giftAid:false, gaHouse:"", gaPostcode:"", gothram:"", nakshatram:"", family:[], notes:"" };''')
    sub('''          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search…"''', '''          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search a donor…" type="search"''')
    sub('''          <div className="grid grid-cols-[1fr,4.5rem,4.5rem] items-end text-[10px] font-bold uppercase tracking-wide text-slate-500 border-b border-slate-200 pb-1.5 px-1">''',
        '''          <button onClick={() => { setDonorsOpen(!donorsOpen); if (donorsOpen) { setQ(""); setFilter(""); } }}
            className={"w-full text-xs font-bold px-3 py-2 rounded-lg " + (showing ? "bg-slate-100 text-slate-600" : "bg-indigo-50 text-indigo-700 border border-indigo-200")}>
            {showing ? (q.trim() || filter ? list.length + " found · Hide all ▲" : "Hide list ▲") : "Show all " + donors.length + " donors ▼"}</button>
          {showing && <div className="grid grid-cols-[1fr,4.5rem,4.5rem] items-end text-[10px] font-bold uppercase tracking-wide text-slate-500 border-b border-slate-200 pb-1.5 px-1">''')
    sub('''            <span>Donor</span><span className="text-center leading-tight">Standing order</span><span className="text-center">Sponsor</span></div>
        </div>''', '''            <span>Donor</span><span className="text-center leading-tight">Standing order</span><span className="text-center">Sponsor</span></div>}
        </div>''')
    sub('''        <div>
          {list.length === 0 ?''', '''        {showing && <div>
          {list.length === 0 ?''')
    sub('''· tap a donor to edit or delete</div>
        </div>''', '''· tap a donor to edit or delete</div>
        </div>}''')
    open(p, "w").write(s)
for p in ["Index.html", os.path.join(os.path.dirname(os.path.abspath(__file__)), "donor-master.jsx")]: run(p)
print("ok")
