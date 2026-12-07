# Donors list: a tag on every row — the member's role (Admin, Rota Lead, Secondary, Volunteer) or "Donor".
import os
def run(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  const isMember = d => okMembers.some(m => donorKeyOf(m.name) === donorKeyOf(d.name));''',
        '''  const memberFor = d => okMembers.find(m => donorKeyOf(m.name) === donorKeyOf(d.name)) || null;
  const isMember = d => !!memberFor(d);
  const tagOf = d => { const m = memberFor(d); if (!m) return { t: "Donor", c: "bg-slate-100 text-slate-600 border-slate-200" };
    if (m.isAdmin) return { t: "Admin", c: "bg-purple-50 text-purple-700 border-purple-200" };
    return m.role === "primary" ? { t: "Rota Lead", c: "bg-indigo-50 text-indigo-700 border-indigo-200" }
      : m.role === "secondary" ? { t: "Secondary", c: "bg-sky-50 text-sky-700 border-sky-200" } : { t: "Volunteer", c: "bg-teal-50 text-teal-700 border-teal-200" }; };''')
    sub('''{d.name}{isMember(d) && <span className="ml-1.5 text-[10px]" title="Member">👥</span>}</span>''',
        '''{d.name}<span className={"ml-1.5 align-middle text-[10px] font-bold px-1.5 py-px rounded border " + tagOf(d).c}>{tagOf(d).t}</span></span>''')
    sub('''<option value="">All</option><option value="member">Members</option>''',
        '''<option value="">All</option><option value="member">Members</option><option value="donor">Donors only (not members)</option>''')
    sub('''(filter === "member" ? isMember(d) :''', '''(filter === "member" ? isMember(d) : filter === "donor" ? !isMember(d) :''')
    open(p, "w").write(s)
for p in ["Index.html", os.path.join(os.path.dirname(__file__), "donor-master.jsx")]: run(p)
print("ok")
