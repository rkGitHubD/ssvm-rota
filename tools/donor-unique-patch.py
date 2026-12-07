# Donor names are unique: every place that adds a donor also checks earlier spellings (aka);
# memberSync merges donors already saved under the same name and never adds two members of one name.
import os
def run(p, main):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  let list = (donors || []).slice(); const renames = [], claimed = new Set(); let added = 0, merged = 0, touched = 0;''',
        '''  let list = [], renames = [], claimed = new Set(), added = 0, merged = 0, touched = 0;
  // donors already saved under the same name (or one's earlier spelling) become one
  (donors || []).forEach(d => { const same = list.find(x => [x.name].concat(x.aka || []).some(n => [d.name].concat(d.aka || []).some(m => donorKeyOf(m) === donorKeyOf(n))));
    if (!same) return list.push(d);
    const rec = { ...same }; Object.keys(d).forEach(k => { const v = rec[k]; if (v === undefined || v === "" || (Array.isArray(v) && !v.length)) rec[k] = d[k]; });
    rec.aka = [...new Set((same.aka || []).concat(d.aka || [], d.name !== same.name ? [d.name] : []))].filter(n => donorKeyOf(n) !== donorKeyOf(same.name)); if (!rec.aka.length) delete rec.aka;
    if (d.name !== same.name && donorKeyOf(d.name) !== donorKeyOf(same.name)) renames.push({ from: d.name, to: same.name });
    list = list.map(x => x === same ? rec : x); merged++; touched++; });''')
    sub('''    if (!hit.length) { list.push({ id: uid(), name,''', '''    if (!hit.length && list.some(d => donorKeyOf(d.name) === donorKeyOf(name))) return;   // two members of the same name: one donor
    if (!hit.length) { list.push({ id: uid(), name,''')
    if main:
        sub('''  const have = donors.find(d => donorKeyOf(d.name) === donorKeyOf(name));
  if (!have) return [...donors, { id: uid(), name, ...det }]''', '''  const have = donors.find(d => [d.name].concat(d.aka || []).some(n => donorKeyOf(n) === donorKeyOf(name)));
  if (!have) return [...donors, { id: uid(), name, ...det }]''')
        sub('''    const have = nd.find(d => donorKey(d.name) === dk);''', '''    const have = nd.find(d => [d.name].concat(d.aka || []).some(n => donorKey(n) === dk));''')
    open(p, "w").write(s)
# (then: members of the same name count once — applied inline, see the commit)
run("Index.html", True); run(os.path.join(os.path.dirname(os.path.abspath(__file__)), "donor-master.jsx"), False)
print("ok")
