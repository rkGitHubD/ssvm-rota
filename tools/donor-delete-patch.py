# Donors: Delete always available (form and a 🗑 on each row), with a confirmation that says what stays.
import sys, os
def run(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''            {form.id && (onOrders(form.name) ? <span className="text-[11px] text-slate-400">On {onOrders(form.name)} standing order{onOrders(form.name) === 1 ? "" : "s"}/sponsorship{onOrders(form.name) === 1 ? "" : "s"} — can't delete</span>
              : delId ? <><button onClick={() => { upDonors(donors.filter(x => x.id !== form.id)); setForm(null); showToast("Donor deleted"); }} className="text-xs bg-red-600 text-white px-2 py-1 rounded">Delete {form.name}</button><button onClick={() => setDelId(false)} className="text-xs text-slate-500">Keep</button></>
              : <button onClick={() => setDelId(true)} className="text-xs text-red-500">Delete donor</button>)}
          </div>''', '''            {form.id && !delId && <button onClick={() => setDelId(true)} className="text-xs font-bold text-red-600 border border-red-200 bg-white hover:bg-red-50 px-3 py-2 rounded-lg">🗑 Delete donor</button>}
          </div>
          {form.id && delId && (
            <div className="bg-red-50 border border-red-200 rounded-xl p-3 space-y-2">
              <div className="text-sm font-bold text-red-700">Delete {form.name} from the donor list?</div>
              <div className="text-xs text-red-800">Their phone, email, Gift Aid and Sankalpam details will be removed.
                {(onOrders(form.name) || formRows.length) ? " What they have given stays in the records under their name"
                  + (onOrders(form.name) ? " (" + onOrders(form.name) + " standing order" + (onOrders(form.name) === 1 ? "" : "s") + "/sponsorship" + (onOrders(form.name) === 1 ? "" : "s") + " still running)" : "")
                  + ", and they will show under \\u201cnames not in the donor list\\u201d." : ""}</div>
              <div className="flex gap-2">
                <button onClick={() => { upDonors(donors.filter(x => x.id !== form.id)); setForm(null); setDelId(false); showToast(form.name + " deleted"); }} className="text-xs font-bold bg-red-600 hover:bg-red-700 text-white px-3 py-2 rounded-lg">Yes, delete</button>
                <button onClick={() => setDelId(false)} className="text-xs text-slate-600 px-3 py-2">Keep</button>
              </div>
            </div>)}''')
    sub('''  const open = d => { setForm({ ...blank, ...d, family: d.family || [] }); setDelId(false);''',
        '''  const open = (d, del) => { setForm({ ...blank, ...d, family: d.family || [] }); setDelId(!!del);''')
    sub('''                <button key={d.id || d.name} onClick={() => open(d)} className="w-full text-left py-2 flex items-center gap-2 hover:bg-slate-50 rounded-lg px-1">''',
        '''                <div key={d.id || d.name} className="flex items-center gap-1">
                <button onClick={() => open(d)} className="flex-1 min-w-0 text-left py-2 flex items-center gap-2 hover:bg-slate-50 rounded-lg px-1">''')
    sub('''                    <div className="text-[10px] text-slate-400">{sum(rs) && sum(rs) !== y ? gbp0(sum(rs)) + " in all" : year}</div>
                  </div>
                </button>); })}''', '''                    <div className="text-[10px] text-slate-400">{sum(rs) && sum(rs) !== y ? gbp0(sum(rs)) + " in all" : year}</div>
                  </div>
                </button>
                <button onClick={() => open(d, true)} className="text-slate-300 hover:text-red-600 px-1.5 py-2 text-sm flex-shrink-0" title={"Delete " + d.name} aria-label={"Delete " + d.name}>🗑</button>
                </div>); })}''')
    open(p, "w").write(s)
for p in ["Index.html", os.path.join(os.path.dirname(__file__), "donor-master.jsx")]: run(p)
print("ok")
