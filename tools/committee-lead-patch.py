# Committee as a Rota Lead choice everywhere: saved as rota.lead = COMMITTEE (+ committee:true)
import re
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:80], s.count(old)); s = s.replace(old, new)

# 1. Global constants and helpers (moved up from the generator)
sub('// Stand-in for "the Committee" as Rota Lead in the generator\'s lists (saved as rota.committee)\nconst COMMITTEE = "__committee__";\n', '')
sub('const POWERED_BY = "Powered by Ramkey Solutions Ltd, U.K.";\n',
 'const POWERED_BY = "Powered by Ramkey Solutions Ltd, U.K.";\n'
 '// "The Committee" as Rota Lead: saved as rota.lead = COMMITTEE (and rota.committee = true)\n'
 'const COMMITTEE = "__committee__";\n'
 'const COMMITTEE_MEMBER = { id: COMMITTEE, name: "Committee", role: "Temple Committee" };\n'
 'const findMember = (members, id) => id === COMMITTEE ? COMMITTEE_MEMBER : (members || []).find(m => m.id === id);\n'
 '// Older saves marked Committee days as { lead:"", committee:true }: read them as lead = COMMITTEE\n'
 'const normRotas = R => { if (!R || typeof R !== "object") return R;\n'
 '  const fix = Object.keys(R).filter(k => R[k] && R[k].committee && !R[k].lead);\n'
 '  if (!fix.length) return R; const n = { ...R }; fix.forEach(k => { n[k] = { ...R[k], lead: COMMITTEE }; }); return n; };\n'
 '// Choosing a Rota Lead in a dropdown: Committee needs no agreement\n'
 'const pickLead = (r, v) => v === COMMITTEE ? { ...r, lead: v, committee: true, leadConfirmed: true }\n'
 '  : { ...r, lead: v, committee: false, ...(r.lead === COMMITTEE ? { leadConfirmed: false } : {}) };\n')

# 2. Every member lookup goes through findMember
pat = re.compile(r'members\.find\(\s*(?:m\s*=>\s*m\.id\s*===\s*|function\(m\)\{\s*return m\.id===)([^()]+?)\s*;?\s*\}?\s*\)')
s, k = pat.subn(lambda m: 'findMember(members, ' + m.group(1).strip() + ')', s); print('lookups', k)

# 3. Loading rotas: old Committee days become lead = COMMITTEE
sub('setRotas(storedRotas);', 'setRotas(normRotas(storedRotas));')
sub('setRotas(g("rota-rotas",        {}));', 'setRotas(normRotas(g("rota-rotas",        {})));')
sub('"rota-rotas":setRotas,', '"rota-rotas":f => setRotas(prev => normRotas(f(prev))),')

# 4. Generator saves lead = COMMITTEE
sub('lead: p.lead === COMMITTEE ? "" : (p.lead || ""), committee: p.lead === COMMITTEE,', 'lead: p.lead || "", committee: p.lead === COMMITTEE,')

# 5. Rota day (admin): Committee in the Rota Lead dropdown
sub('''<select value={local.lead||""} onChange={e=>setLocal({...local,lead:e.target.value})}
                className="w-full border border-slate-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white">
                <option value="">— Not assigned</option>
''', '''<select value={local.lead||""} onChange={e=>setLocal(pickLead(local, e.target.value))}
                className="w-full border border-slate-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white">
                <option value="">— Not assigned</option>
                <option value={COMMITTEE}>🏛 Committee</option>
''')

# 6. Rota sheet: Committee in the Rota Lead dropdown (saved as a name)
sub('''<select value={s.rotaLead||""} onChange={e=>up({rotaLead:e.target.value})} disabled={isClosed}
                className="flex-1 border border-slate-200 rounded-lg px-2 py-1 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-300 bg-white">
                <option value="">— Select</option>
''', '''<select value={s.rotaLead||""} onChange={e=>up({rotaLead:e.target.value})} disabled={isClosed}
                className="flex-1 border border-slate-200 rounded-lg px-2 py-1 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-300 bg-white">
                <option value="">— Select</option>
                <option value="Committee">🏛 Committee</option>
''')

# 7. The temple bag stays with the last person who led, not the Committee
sub('(rotas[s.key] || {}).lead).slice(-1)[0];', '(rotas[s.key] || {}).lead && (rotas[s.key] || {}).lead !== COMMITTEE).slice(-1)[0];')
open(p, 'w').write(s)
