# Members screen: the role filters become multi-select. roleFilter is now an
# array of keys ([] = All); a member shows if they match ANY ticked filter
# ("admin" matches isAdmin, the others match role). The PDF uses the same list.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, new)

sub('const [roleFilter, setRoleFilter] = useState("all");',
    'const [roleFilter, setRoleFilter] = useState([]);   // [] = All; else any of "admin","primary","secondary","volunteer"')

sub('.filter(m => roleFilter==="all" || (roleFilter==="admin" ? !!m.isAdmin : m.role===roleFilter))',
    '.filter(m => roleFilter.length===0 || roleFilter.some(r => r==="admin" ? !!m.isAdmin : m.role===r))')

sub('''    const label = roleFilter==="all" ? "All members" : roleFilter==="admin" ? "Admins" : roleFilter==="secondary" ? "Secondary members" : roleLabel(roleFilter) + "s";''',
'''    const plural = { admin:"Admins", primary:"Rota Leads", secondary:"Secondary", volunteer:"Volunteers" };
    const label = roleFilter.length===0 ? "All members"
      : MEMBER_FILTERS.filter(([r])=>roleFilter.includes(r)).map(([r])=>plural[r]).join(" + ");''')

sub('''              <button key={r} onClick={()=>setRoleFilter(r)}
                className={`px-3 py-1.5 rounded-md text-xs font-semibold transition-colors ${roleFilter===r?"bg-white text-slate-700 shadow-sm":"text-slate-500 hover:text-slate-700"}`}>''',
'''              <button key={r} onClick={()=>setRoleFilter(r==="all" ? [] : roleFilter.includes(r) ? roleFilter.filter(x=>x!==r) : [...roleFilter, r])}
                className={`px-3 py-1.5 rounded-md text-xs font-semibold transition-colors ${(r==="all" ? roleFilter.length===0 : roleFilter.includes(r))?"bg-white text-slate-700 shadow-sm":"text-slate-500 hover:text-slate-700"}`}>''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
