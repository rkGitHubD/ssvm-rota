# Donors and Sankalpam details: pick any donor from the full list to add / edit / delete;
# the table stays to current sponsors with details.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''  const [all, setAll] = useState(false);''', '''  const [pick, setPick] = useState("");
  const pickD = donors.find(d => donorKeyOf(d.name) === donorKeyOf(pick));
  const openPick = () => { const t = pick.trim(); if (!t) return;
    setForm(pickD ? { ...pickD, family: pickD.family || [] } : { name: t, family: [] }); setPick(""); setDelId(null); };''')
sub('''(all ? donors : mainList).filter(''', '''mainList.filter(''')
sub('''        <div className="flex gap-2 flex-wrap items-center">
          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search name, gothram, family…" className={ic + " flex-1 min-w-[10rem]"}/>
          <button onClick={() => setAll(!all)} className="text-xs font-semibold text-indigo-600 px-1">{all ? "Only sponsoring with details" : "Show all donors (" + donors.length + ")"}</button>
          {!form && <button onClick={() => setForm({ name: "", family: [] })} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ Donor</button>}
        </div>''',
'''        <div className="bg-slate-50 border border-slate-200 rounded-xl p-2.5 flex gap-2 flex-wrap items-center">
          <input value={pick} onChange={e => setPick(e.target.value)} onKeyDown={e => { if (e.key === "Enter") openPick(); }} list="db-all-donors" autoComplete="off"
            placeholder={"Pick a donor (" + donors.length + ") or type a new name"} className={ic + " flex-1 min-w-[12rem]"}/>
          <datalist id="db-all-donors">{donors.map(d => <option key={d.id || d.name} value={d.name}/>)}</datalist>
          <button onClick={openPick} disabled={!pick.trim()} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold disabled:opacity-40">
            {!pick.trim() ? "Open" : pickD ? "Edit / delete" : "+ Add new donor"}</button>
        </div>''')
sub('''              <button onClick={() => setForm(null)} className="text-xs text-slate-500 px-2">Cancel</button>
            </div>
          </div>)}
        {rows.length === 0 ? <p className="text-sm text-slate-400 text-center py-3">{q ? "No donors match." : all ? "No donors yet." : "No current sponsors with Sankalpam details yet."}</p> : (''',
'''              <button onClick={() => setForm(null)} className="text-xs text-slate-500 px-2">Cancel</button>
              <span className="flex-1"/>
              {form.id && (uses(form.name) ? <span className="text-[11px] text-slate-400 self-center">On {uses(form.name)} sponsorship{uses(form.name) > 1 ? "s" : ""} — can't delete</span>
                : delId === form.id ? <><button onClick={() => { upDonors(donors.filter(x => x.id !== form.id)); setDelId(null); setForm(null); showToast("Donor deleted"); }} className="text-xs bg-red-600 text-white px-3 py-2 rounded-lg font-bold">Yes, delete</button>
                    <button onClick={() => setDelId(null)} className="text-xs text-slate-500 px-2">Keep</button></>
                : <button onClick={() => setDelId(form.id)} className="text-xs text-red-600 border border-red-200 bg-white px-3 py-2 rounded-lg font-bold">Delete donor</button>)}
            </div>
          </div>)}
        {mainList.length > 0 && <div className="flex items-center gap-2"><span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex-1">Sponsoring now, with Sankalpam details</span>
          {mainList.length > 8 && <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search…" className={ic + " w-40"}/>}</div>}
        {rows.length === 0 ? <p className="text-sm text-slate-400 text-center py-3">{q ? "No donors match." : "No current sponsors with Sankalpam details yet — pick a donor above to add them."}</p> : (''')
open(p, "w").write(s)
print("ok")
