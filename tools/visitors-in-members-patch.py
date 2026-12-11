# Members screen: visitors in the same list as members, tagged "Visitor" (no separate section)
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)

sub('''{section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config} visitorCount={userRole==="admin" ? visitors.length : 0}/>}
      {section==="members" && userRole==="admin" && upVisitors && <MDVisitors visitors={visitors} upVisitors={upVisitors} members={members} showToast={showToast}/>}''',
'''{section==="members"      && <MDMembers     members={members} upMembers={upMembers} showToast={showToast} config={config}
        visitors={userRole==="admin" && upVisitors ? visitors : []} upVisitors={userRole==="admin" ? upVisitors : null}/>}''')

sub('function MDMembers({ members, upMembers, showToast, config={}, visitorCount=0 }) {',
'''function MDMembers({ members, upMembers, showToast, config={}, visitors=[], upVisitors=null }) {
  const visitorCount = visitors.length;
  // Visitors (from the QR code) show in the same list, tagged "Visitor"
  const vRows = visitors.slice().sort((a, b) => String(b.joinedAt || "").localeCompare(String(a.joinedAt || "")))
    .map(v => ({ ...v, _visitor: true, role: "visitor", notes: "" }));
  const putVisitor = (id, ch) => upVisitors && upVisitors(visitors.map(v => v.id === id ? { ...v, ...ch } : v));
  const copyText = (txt, what) => { try { navigator.clipboard.writeText(txt); showToast(what + " copied"); } catch (e) { showToast("Couldn't copy", "error"); } };
  const VOL = { pending:["🙋 Wants to volunteer","bg-amber-100 text-amber-700 border-amber-200"], accepted:["✅ Volunteer accepted","bg-emerald-100 text-emerald-700 border-emerald-200"], declined:["Volunteer: declined","bg-slate-100 text-slate-500 border-slate-200"] };
  const vMember = v => members.some(m => (v.email && m.email && m.email.toLowerCase() === v.email.toLowerCase()) || (v.phone && m.phone && m.phone.replace(/\\D/g, "") === v.phone.replace(/\\D/g, "")));''')

# filtering includes visitors
sub('''  const filtered = members
    .filter(m => roleFilter.length===0 || roleFilter.some(r => r==="admin" ? !!m.isAdmin : m.role===r))
    .filter(m => !search || (m.name+m.email+m.phone).toLowerCase().includes(search.toLowerCase()))
    .sort(function(a,b){ var pa = (a.approved===false||a.approved==="rejected") ? -1 : 1; var pb = (b.approved===false||b.approved==="rejected") ? -1 : 1; return pa - pb; });''',
'''  const filtered = members.slice()
    .sort(function(a,b){ var pa = (a.approved===false||a.approved==="rejected") ? -1 : 1; var pb = (b.approved===false||b.approved==="rejected") ? -1 : 1; return pa - pb; })
    .concat(vRows)
    .filter(m => roleFilter.length===0 || roleFilter.some(r => r==="admin" ? !!m.isAdmin : m.role===r))
    .filter(m => !search || ((m.name||"")+(m.email||"")+(m.phone||"")).toLowerCase().includes(search.toLowerCase()));
  const vShown = filtered.filter(m => m._visitor);
  const vToAdd = vShown.filter(v => v.whatsapp && !v.addedToGroup), vEmails = vShown.filter(v => v.weeklyEmail && v.email);''')

sub('''  const remove = id => { upMembers(members.filter(m=>m.id!==id)); showToast("Member removed");''',
'''  const remove = id => { if (confirmDel && confirmDel._visitor) { upVisitors && upVisitors(visitors.filter(v => v.id !== id)); showToast("Visitor removed"); setConfirmDel(null); return; }
    upMembers(members.filter(m=>m.id!==id)); showToast("Member removed");''')

sub('''const MEMBER_FILTERS = [["all","All"],["admin","⚙️ Admin"],["primary","🎯 Rota Lead"],["secondary","🟣 Secondary"],["volunteer","🙋 Volunteer"]];''',
'''const MEMBER_FILTERS = [["all","All"],["admin","⚙️ Admin"],["primary","🎯 Rota Lead"],["secondary","🟣 Secondary"],["volunteer","🙋 Volunteer"]].concat(visitorCount ? [["visitor","🪷 Visitor"]] : []);''')

# print: role label / status for visitors
sub('''    const plural = { admin:"Admins", primary:"Rota Leads", secondary:"Secondary", volunteer:"Volunteers" };''',
'''    const plural = { admin:"Admins", primary:"Rota Leads", secondary:"Secondary", volunteer:"Volunteers", visitor:"Visitors" };''')
sub('''    const status = m => m.approved===false ? "Pending" : m.approved==="rejected" ? "Declined" : "Active";''',
'''    const status = m => m._visitor ? "Visitor" : m.approved===false ? "Pending" : m.approved==="rejected" ? "Declined" : "Active";''')
sub('''rows: list.map((m,i)=>({ cells:[i+1, escHtml(m.name), escHtml(roleLabel(m.role)),''', '''rows: list.map((m,i)=>({ cells:[i+1, escHtml(m.name), m._visitor ? "Visitor" : escHtml(roleLabel(m.role)),''')
sub('''["Admins", list.filter(m=>m.isAdmin).length]],''', '''["Admins", list.filter(m=>m.isAdmin).length]].concat(list.some(m=>m._visitor) ? [["Visitors", list.filter(m=>m._visitor).length]] : []),''')
sub('''stats: [["Members", list.length],''', '''stats: [["Members", list.filter(m=>!m._visitor).length],''')

# counter + copy buttons
sub('''          <span className="text-xs text-slate-400">{filtered.length}/{members.length}</span>''',
'''          <span className="text-xs text-slate-400">{filtered.length}/{members.length + visitorCount}</span>''')
sub('''            className="text-xs bg-indigo-600 text-white px-3 py-1.5 rounded-lg font-bold hover:bg-indigo-700 disabled:opacity-40 whitespace-nowrap">📄 PDF</button>
        </div>''', '''            className="text-xs bg-indigo-600 text-white px-3 py-1.5 rounded-lg font-bold hover:bg-indigo-700 disabled:opacity-40 whitespace-nowrap">📄 PDF</button>
          {roleFilter.includes("visitor") && <>
            <button onClick={() => copyText(vToAdd.map(v => v.name + " " + v.phone).join("\\n"), vToAdd.length + " WhatsApp numbers")} disabled={!vToAdd.length}
              className="text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-lg font-bold disabled:opacity-40 whitespace-nowrap">Copy {vToAdd.length} to add to WhatsApp</button>
            <button onClick={() => copyText(vEmails.map(v => v.email).join(", "), vEmails.length + " email" + (vEmails.length === 1 ? "" : "s"))} disabled={!vEmails.length}
              className="text-xs bg-sky-600 text-white px-3 py-1.5 rounded-lg font-bold disabled:opacity-40 whitespace-nowrap">Copy {vEmails.length} email{vEmails.length === 1 ? "" : "s"}</button>
          </>}
        </div>''')

# row: same card, visitor variant of badges and buttons
sub('''                  <div className="font-semibold text-slate-800 text-sm flex items-center gap-1.5 flex-wrap">{m.name}
                    {logins && (logins[m.id]''', '''                  <div className="font-semibold text-slate-800 text-sm flex items-center gap-1.5 flex-wrap">{m.name}
                    {m._visitor && <span className="text-[11px] bg-slate-100 text-slate-500 border border-slate-200 px-1.5 py-0.5 rounded-full font-semibold whitespace-nowrap">Joined {shortDate(m.joinedAt)}</span>}
                    {!m._visitor && logins && (logins[m.id]''')
sub('''                  {cleanNotes(m.notes) && <div className="text-xs text-slate-400 italic truncate mt-0.5">"{cleanNotes(m.notes)}"</div>}
                </div>''', '''                  {cleanNotes(m.notes) && <div className="text-xs text-slate-400 italic truncate mt-0.5">"{cleanNotes(m.notes)}"</div>}
                  {m._visitor && <div className="text-xs text-slate-500 flex flex-wrap gap-x-3 mt-0.5">
                    <span>{m.whatsapp ? (m.addedToGroup ? "💬 In WhatsApp group" : "💬 Wants WhatsApp group") : "💬 No WhatsApp"}</span>
                    <span>{m.weeklyEmail ? "📧 Wants weekly email" : "📧 No email"}</span>
                    {waLink(m.phone) && <a href={waLink(m.phone)} target="_blank" rel="noopener" className="text-emerald-700 underline">WhatsApp</a>}
                  </div>}
                </div>
                {m._visitor && m.volunteer && VOL[m.volunteer] && <span className={"text-xs border px-2 py-0.5 rounded-full font-bold flex-shrink-0 " + VOL[m.volunteer][1]}>{VOL[m.volunteer][0]}</span>}
                {m._visitor && vMember(m) && <span className="text-xs bg-indigo-100 text-indigo-700 border border-indigo-200 px-2 py-0.5 rounded-full font-bold flex-shrink-0">Registered member</span>}''')
sub('''<span className={`text-xs px-2.5 py-1 rounded-full font-semibold flex-shrink-0 ${m.role==="primary"?"bg-indigo-100 text-indigo-600":m.role==="secondary"?"bg-violet-100 text-violet-600":"bg-emerald-100 text-emerald-600"}`}>{roleLabel(m.role)}</span>
                <div className="flex flex-wrap gap-1 w-full md:w-auto justify-end flex-shrink-0">''',
'''<span className={`text-xs px-2.5 py-1 rounded-full font-semibold flex-shrink-0 ${m._visitor?"bg-pink-100 text-pink-700":m.role==="primary"?"bg-indigo-100 text-indigo-600":m.role==="secondary"?"bg-violet-100 text-violet-600":"bg-emerald-100 text-emerald-600"}`}>{m._visitor ? "Visitor" : roleLabel(m.role)}</span>
                {m._visitor ? <div className="flex flex-wrap gap-1 w-full md:w-auto justify-end flex-shrink-0">
                  {m.whatsapp && <button onClick={() => putVisitor(m.id, { addedToGroup: !m.addedToGroup })}
                    className={"text-xs px-2.5 py-1.5 rounded-lg font-medium border " + (m.addedToGroup ? "bg-emerald-50 border-emerald-200 text-emerald-700" : "bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100")}>
                    {m.addedToGroup ? "✓ Added to group" : "Mark added to group"}</button>}
                  <button onClick={()=>setConfirmDel(m)} className="text-xs bg-red-50 border border-red-200 text-red-500 px-2.5 py-1.5 rounded-lg hover:bg-red-100 font-medium">Delete</button>
                </div> :
                <div className="flex flex-wrap gap-1 w-full md:w-auto justify-end flex-shrink-0">''')
# close the conditional after the member buttons div
sub('''                  <button onClick={()=>setConfirmDel(m)} className="text-xs bg-red-50 border border-red-200 text-red-500 px-2.5 py-1.5 rounded-lg hover:bg-red-100 font-medium">Delete</button>
                </div>
              </div>
            ))}''', '''                  <button onClick={()=>setConfirmDel(m)} className="text-xs bg-red-50 border border-red-200 text-red-500 px-2.5 py-1.5 rounded-lg hover:bg-red-100 font-medium">Delete</button>
                </div>}
              </div>
            ))}''')
sub('''<h3 className="font-bold text-slate-800 text-center mb-1">Delete Member?</h3>''', '''<h3 className="font-bold text-slate-800 text-center mb-1">{confirmDel._visitor ? "Delete Visitor?" : "Delete Member?"}</h3>''')
sub('''<p className="font-semibold">{members.length===0?"No members yet":"No results"}</p>''',
'''<p className="font-semibold">{members.length + visitorCount===0?"No members yet":roleFilter.length===1 && roleFilter[0]==="visitor" && !search ? "No visitors yet — print the QR code from Settings" : "No results"}</p>''')
open(p, 'w').write(s)
