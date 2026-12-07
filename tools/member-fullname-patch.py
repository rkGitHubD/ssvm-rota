# Members get a "Full name" (as on standing orders / the bank), separate from their user name.
# Add members: a donor saved under a member's full name joins that member's donor entry (member's
# name shown, full name kept as an earlier spelling), so their standing orders tick against them.
# Standing orders and sponsorships keep the full name (it is matched, not renamed).
import os
def run(p, main):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  const hits = {};
  ok.forEach(m => { hits[m.id] = list.filter(d => byName(d, m.name)); hits[m.id].forEach(d => claimed.add(d)); });''',
        '''  const hits = {};
  const full = m => { const f = (m.fullName || "").trim(); return f && donorKeyOf(f) !== donorKeyOf(m.name) ? f : ""; };
  ok.forEach(m => { hits[m.id] = list.filter(d => byName(d, m.name) || (full(m) && byName(d, full(m)))); hits[m.id].forEach(d => claimed.add(d)); });''')
    sub('''    if (!hit.length) { list.push({ id: uid(), name, ...(m.phone''', '''    if (!hit.length) { list.push({ id: uid(), name, ...(full(m) ? { aka: [full(m)] } : {}), ...(m.phone''')
    sub('''    if (!rest.length && keep.name === name && (keep.contact || !m.phone) && (keep.email || !m.email)) return;''',
        '''    if (!rest.length && keep.name === name && (keep.contact || !m.phone) && (keep.email || !m.email) && (!full(m) || byName(keep, full(m)))) return;''')
    sub('''    hit.forEach(d => { if (d.name !== name) renames.push({ from: d.name, to: name }); });
    rec.aka = [...new Set(hit.flatMap(d => [d.name].concat(d.aka || [])))].filter(n => donorKeyOf(n) !== donorKeyOf(name));''',
        '''    hit.forEach(d => { if (d.name !== name && !(full(m) && donorKeyOf(d.name) === donorKeyOf(full(m)))) renames.push({ from: d.name, to: name }); });
    rec.aka = [...new Set(hit.flatMap(d => [d.name].concat(d.aka || [])).concat(full(m) ? [full(m)] : []))].filter(n => donorKeyOf(n) !== donorKeyOf(name));''')
    if main:
        sub('''          <Field label="Full Name *"  value={form.name}  onChange={v=>setForm({...form,name:v})}  placeholder="e.g. Priya Sharma"/>''',
            '''          <Field label="Name * (user name)"  value={form.name}  onChange={v=>setForm({...form,name:v})}  placeholder="e.g. Priya"/>
          <Field label="Full name (as on standing orders / bank)" value={form.fullName||""} onChange={v=>setForm({...form,fullName:v})} placeholder="e.g. Priya Lakshmi Sharma"/>''')
    open(p, "w").write(s)
run("Index.html", True); run(os.path.join(os.path.dirname(os.path.abspath(__file__)), "donor-master.jsx"), False)
print("ok")
