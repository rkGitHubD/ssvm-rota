# Members screen: role filter gains Admin / Secondary / Volunteer (the old
# "Volunteer" button actually filtered Secondary), and a PDF button prints the
# filtered list as an A4 table through printTableReport.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, new)

sub('{section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast}/>}',
    '{section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config}/>}')

sub('function MDMembers({ members, upMembers, showToast }) {',
    'function MDMembers({ members, upMembers, showToast, config={} }) {')

sub('.filter(m => roleFilter==="all" || m.role===roleFilter)',
    '.filter(m => roleFilter==="all" || (roleFilter==="admin" ? !!m.isAdmin : m.role===roleFilter))')

sub('''  const primary=members.filter(m=>m.role==="primary").length;''',
'''  const MEMBER_FILTERS = [["all","All"],["admin","⚙️ Admin"],["primary","🎯 Rota Lead"],["secondary","🟣 Secondary"],["volunteer","🙋 Volunteer"]];
  const printMembers = () => {
    const label = roleFilter==="all" ? "All members" : roleFilter==="admin" ? "Admins" : roleFilter==="secondary" ? "Secondary members" : roleLabel(roleFilter) + "s";
    const list = filtered.slice().sort((a,b)=>a.name.localeCompare(b.name));
    const status = m => m.approved===false ? "Pending" : m.approved==="rejected" ? "Declined" : "Active";
    const ok = printTableReport({
      title: "Members — " + label,
      subtitle: search ? "Search: " + search : "",
      fileTitle: "Members - " + label,
      config,
      head: [["#",5,"c"],["Name",24],["Role",12],["Admin",8,"c"],["Phone",17],["Email",25],["Status",9]],
      rows: list.map((m,i)=>({ cells:[i+1, escHtml(m.name), escHtml(roleLabel(m.role)), m.isAdmin?"Yes":"", escHtml(m.phone||""), escHtml(m.email||""), status(m)] })),
      stats: [["Members", list.length], ["Rota Leads", list.filter(m=>m.role==="primary").length], ["Secondary", list.filter(m=>m.role==="secondary").length], ["Volunteers", list.filter(m=>m.role==="volunteer").length], ["Admins", list.filter(m=>m.isAdmin).length]],
    });
    if (!ok) showToast("Allow pop-ups to print the list","error");
  };
  const primary=members.filter(m=>m.role==="primary").length;''')

sub('''            {[["all","All"],["primary","🎯 Rota Lead"],["secondary","🙋 Volunteer"]].map(([r,l])=>(
              <button key={r} onClick={()=>setRoleFilter(r)}''',
'''            {MEMBER_FILTERS.map(([r,l])=>(
              <button key={r} onClick={()=>setRoleFilter(r)}''')

sub('''          <span className="text-xs text-slate-400">{filtered.length}/{members.length}</span>''',
'''          <span className="text-xs text-slate-400">{filtered.length}/{members.length}</span>
          <button onClick={printMembers} disabled={filtered.length===0}
            className="text-xs bg-indigo-600 text-white px-3 py-1.5 rounded-lg font-bold hover:bg-indigo-700 disabled:opacity-40 whitespace-nowrap">📄 PDF</button>''')

# The filter row now has five buttons: let it wrap on phones
sub('''          <div className="flex bg-slate-100 rounded-lg p-0.5 gap-0.5">
            {MEMBER_FILTERS''', '''          <div className="flex flex-wrap bg-slate-100 rounded-lg p-0.5 gap-0.5">
            {MEMBER_FILTERS''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
