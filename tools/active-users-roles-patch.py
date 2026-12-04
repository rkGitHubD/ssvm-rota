# Active users, part 2: a per-role count line in the list, and Rota Leads get
# the pill too (the server sends them Secondary members and Volunteers only;
# supabase/active-users.sql must be re-run).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, new)

sub('function ActiveUsers({ users }) {', 'function ActiveUsers({ users, scope="admin" }) {')

sub('''  const now = users.filter(u => u.secondsAgo < ONLINE_SECS), earlier = users.filter(u => u.secondsAgo >= ONLINE_SECS);''',
'''  const now = users.filter(u => u.secondsAgo < ONLINE_SECS), earlier = users.filter(u => u.secondsAgo >= ONLINE_SECS);
  // Online now, by role (admins counted once, as Admin)
  const kinds = (scope === "admin" ? [["admin","⚙️","Admin","Admins"]] : []).concat([
    ["primary","🎯","Rota Lead","Rota Leads"], ["secondary","🟣","Secondary","Secondary"], ["volunteer","🙋","Volunteer","Volunteers"]]);
  const kindOf = u => scope === "admin" && u.isAdmin ? "admin" : u.role;
  const counts = kinds.map(([k, icon, one, many]) => { const n = now.filter(u => kindOf(u) === k).length; return { k, icon, n, label: n === 1 ? one : many }; })
    .filter(c => scope === "admin" || c.k !== "primary");''')

sub('''          <div className="px-3 py-2 text-xs font-bold text-slate-500 uppercase tracking-wider bg-slate-50 border-b border-slate-100">Online now · {now.length}</div>''',
'''          <div className="px-3 py-2 text-xs font-bold text-slate-500 uppercase tracking-wider bg-slate-50 border-b border-slate-100">Online now · {now.length}</div>
          <div className="grid grid-cols-2 gap-1.5 px-3 py-2.5 border-b border-slate-100">
            {counts.map(c => (
              <div key={c.k} className={"flex items-center gap-1.5 rounded-lg px-2 py-1.5 text-xs " + (c.n ? "bg-indigo-50 text-indigo-800" : "bg-slate-50 text-slate-400")}>
                <span>{c.icon}</span><b className="tabular-nums">{c.n}</b><span className="truncate">{c.label}</span>
              </div>
            ))}
          </div>''')

sub('''Online = app open on screen in the last 2 minutes. Only admins see this.''',
    '''Online = app open on screen in the last 2 minutes. {scope === "admin" ? "Rota Leads see only Secondary members and Volunteers." : "You see Secondary members and Volunteers."}''')

sub('''if (!stopped && res && Array.isArray(res.users)) setOnlineUsers(userRole === "admin" ? res.users : null);''',
    '''if (!stopped && res && Array.isArray(res.users)) setOnlineUsers(userRole === "admin" || userRole === "rota-lead" ? res.users : null);''')

sub('''              {isAdmin && <ActiveUsers users={onlineUsers}/>}''',
    '''              {(isAdmin || isRotaLead) && <ActiveUsers users={onlineUsers} scope={isAdmin ? "admin" : "lead"}/>}''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
