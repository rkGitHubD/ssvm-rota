# Sponsorships: the "Sponsorships and donations" card folds (holds the list of all
# sponsorships); the Donors panel goes — the donor list stays in the data and is
# still offered when typing a donor's name (new names are added on save).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)
# Donors panel out
a = s.index("      {/* Donor list */}"); b = s.index("      {/* All records */}")
s = s[:a] + s[b:]
# fold state
sub('''  const [donorOpen, setDonorOpen] = useState(false);''', '''  const [listOpen, setListOpen] = useState(false);''')
# header becomes the fold toggle
sub('''        <div className="flex items-center gap-3">
          <h2 className="font-bold text-slate-800 flex-1">🤝 Sponsorships and donations</h2>
          {!form && <button onClick={()=>setForm(blank)} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-xl text-sm font-bold">+ New sponsorship</button>}
        </div>''', '''        <div className="flex items-center gap-2 flex-wrap">
          <button onClick={()=>setListOpen(!listOpen)} className="flex-1 min-w-[12rem] flex items-center gap-2 text-left">
            <h2 className="font-bold text-slate-800">🤝 Sponsorships and donations</h2>
            <span className="bg-slate-100 text-slate-600 text-xs font-semibold px-2 py-0.5 rounded-full">{records.length}</span>
          </button>
          {!form && <button onClick={()=>setForm(blank)} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-xl text-sm font-bold">+ New sponsorship</button>}
          <button onClick={()=>setListOpen(!listOpen)} className={"text-xs font-bold px-3 py-2 rounded-xl " + (listOpen ? "bg-slate-100 text-slate-600" : "bg-indigo-50 text-indigo-700 border border-indigo-200")}>{listOpen ? "Hide list ▲" : "Show list ▼"}</button>
        </div>''')
# the list only when open
a = s.index("      {/* All records */}\n"); b = s.index("      {/* Item-wise report */}")
s = s[:a] + "      {/* All records */}\n      {listOpen && (<>\n" + s[a + len("      {/* All records */}\n"):b] + "      </>)}\n\n" + s[b:]
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
