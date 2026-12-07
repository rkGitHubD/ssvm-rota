# Donors: names on standing orders/sponsorships that aren't donors can be linked to an existing donor
# or member ("Same person as…" — the name is kept as their full name / earlier spelling) or added as new.
import os
def run(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  const addLoose = ls => {''', '''  // the standing order / sponsorship name is the same person as an existing donor: keep it as their other name
  const linkLoose = (l, id) => { const d = donors.find(x => x.id === id); if (!d) return;
    upDonors(donors.map(x => x === d ? { ...x, aka: [...new Set((x.aka || []).concat(l.name))] } : x)); showToast(l.name + " linked to " + d.name); };
  const addLoose = ls => {''')
    sub('''            <span className="flex-1 text-sm font-bold text-slate-800">⚠️ {looseList.length} on standing orders or sponsorships but not in the donor list</span>''',
        '''            <span className="flex-1 text-sm font-bold text-slate-800">⚠️ {looseList.length} name{looseList.length === 1 ? "" : "s"} on standing orders or sponsorships not matched to a donor</span>''')
    sub('''          {showLoose && <div className="px-3 pb-3 space-y-2">
            <button onClick={() => addLoose(looseList)}''', '''          {showLoose && <div className="px-3 pb-3 space-y-2">
            <p className="text-xs text-slate-500">For each name: if it's someone already in the list (often a member's full bank name), choose them under <b>Same person as…</b> — the name is kept so their standing order ticks against them. If it's someone new, tap <b>+ Add</b>.</p>
            <button onClick={() => addLoose(looseList)}''')
    sub('''                <span className="flex-1 min-w-0 text-sm text-slate-800 truncate">{l.name} <span className="text-[11px] text-slate-400">· {[...l.what].join(", ")}</span></span>
                <button onClick={() => addLoose([l])} className="text-xs font-bold text-indigo-600 px-2">+ Add</button>''',
        '''                <span className="flex-1 min-w-0 text-sm text-slate-800 break-words">{l.name} <span className="text-[11px] text-slate-400">· {[...l.what].join(", ")}</span></span>
                <select value="" onChange={e => linkLoose(l, e.target.value)} className="border border-slate-200 rounded-lg px-1.5 py-1 text-xs bg-white max-w-[9rem]">
                  <option value="">Same person as…</option>{donors.filter(d => d.id).slice().sort((a, b) => a.name.localeCompare(b.name)).map(d => <option key={d.id} value={d.id}>{d.name}</option>)}</select>
                <button onClick={() => addLoose([l])} className="text-xs font-bold text-indigo-600 px-2 whitespace-nowrap">+ Add</button>''')
    open(p, "w").write(s)
for p in ["Index.html", os.path.join(os.path.dirname(os.path.abspath(__file__)), "donor-master.jsx")]: run(p)
print("ok")
