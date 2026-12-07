# Donors: the "Members are donors too" box lists who — members to be added, donors taking their member
# name, duplicates merged into whom, and donors whose phone/email/full name is filled in.
import os
def run(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  let list = [], renames = [], claimed = new Set(), added = 0, merged = 0, touched = 0;''',
        '''  let list = [], renames = [], claimed = new Set(), added = 0, merged = 0, touched = 0;
  const addedNames = [], merges = [], filled = [];''')
    sub('''    list = list.map(x => x === same ? rec : x); merged++; touched++; });''',
        '''    list = list.map(x => x === same ? rec : x); merged++; touched++; merges.push({ from: d.name, to: same.name }); });''')
    sub('''{ email: m.email.trim() } : {}) }); added++; return; }''', '''{ email: m.email.trim() } : {}) }); added++; addedNames.push(name); return; }''')
    sub('''    list = list.filter(d => !rest.includes(d)).map(d => d === keep ? rec : d); merged += rest.length; });''',
        '''    rest.forEach(r => merges.push({ from: r.name, to: name }));
    if (!rest.length && keep.name === name) filled.push(name);
    list = list.filter(d => !rest.includes(d)).map(d => d === keep ? rec : d); merged += rest.length; });''')
    sub('''renames, added, merged, changed: added + touched > 0 };''', '''renames, added, merged, addedNames, merges, filled, changed: added + touched > 0 };''')
    sub('''  const [donorsOpen, setDonorsOpen] = useState(false);''', '''  const [donorsOpen, setDonorsOpen] = useState(false);
  const [syncWho, setSyncWho] = useState(false);''')
    sub('''          <div className="flex-1 min-w-[12rem] text-xs text-sky-900"><b>👥 Members are donors too.</b> {pendingMembers ? pendingMembers + " member" + (pendingMembers === 1 ? " isn't" : "s aren't") + " in the donor list yet. " : ""}''',
        '''          <div className="flex-1 min-w-[12rem] text-xs text-sky-900"><b>👥 Members are donors too.</b> {sync.added ? sync.added + " member" + (sync.added === 1 ? " isn't" : "s aren't") + " in the donor list yet. " : ""}''')
    sub('''            {sync.merged ? sync.merged + " duplicate" + (sync.merged === 1 ? "" : "s") + " will be merged. " : ""}No one is added twice.</div>
          <button onClick={applySync}''', '''            {sync.merged ? sync.merged + " duplicate" + (sync.merged === 1 ? "" : "s") + " will be merged. " : ""}{sync.filled.length ? sync.filled.length + " donor" + (sync.filled.length === 1 ? " gets" : "s get") + " details from their member record. " : ""}No one is added twice.</div>
          <button onClick={() => setSyncWho(!syncWho)} className="text-xs font-bold text-sky-700 px-2 py-2">{syncWho ? "Hide ▲" : "See who ▼"}</button>
          <button onClick={applySync}''')
    sub('''          <button onClick={applySync} className="bg-sky-600 hover:bg-sky-700 text-white px-3 py-2 rounded-xl text-xs font-bold">Add members</button>
        </div>)}''', '''          <button onClick={applySync} className="bg-sky-600 hover:bg-sky-700 text-white px-3 py-2 rounded-xl text-xs font-bold">Add members</button>
          {syncWho && (
            <div className="w-full bg-white border border-sky-100 rounded-xl p-2.5 text-xs text-slate-700 space-y-1.5">
              {sync.addedNames.length > 0 && <div><b className="text-sky-800">➕ Added to the donor list:</b> {sync.addedNames.join(", ")}</div>}
              {sync.renames.length > 0 && <div><b className="text-sky-800">✏️ Take their member name:</b> {sync.renames.map(r => r.from + " → " + r.to).join(", ")}</div>}
              {sync.merges.length > 0 && <div><b className="text-sky-800">🔗 Merged (same person):</b> {sync.merges.map(r => r.from + " into " + r.to).join(", ")}</div>}
              {sync.filled.length > 0 && <div><b className="text-sky-800">📇 Phone, email or full name filled in from Members:</b> {sync.filled.join(", ")}</div>}
            </div>)}
        </div>)}''')
    open(p, "w").write(s)
for p in ["Index.html", os.path.join(os.path.dirname(os.path.abspath(__file__)), "donor-master.jsx")]: run(p)
print("ok")
