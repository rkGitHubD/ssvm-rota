# Header, top right: online pill, user chip and sign-out as one matching set:
# same height (36px), rounded-full, translucent white on the indigo header.
# User chip = initials avatar in the role's colour + name + role underneath.
# "Out" becomes a round sign-out icon button (title/aria-label "Sign out").
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:90]
    s = s.replace(old, new)

sub('''    ? { icon:"⚙️", label:"Administrator", cls:"bg-amber-500 bg-opacity-70 border-amber-400 border-opacity-40 text-amber-100" }
    : isRotaLead
    ? { icon:"🎯", label:"Rota Lead",     cls:"bg-emerald-500 bg-opacity-70 border-emerald-400 border-opacity-40 text-emerald-100" }
    : isSecondary
    ? { icon:"🟣", label:"Secondary",     cls:"bg-violet-500 bg-opacity-70 border-violet-400 border-opacity-40 text-violet-100" }
    : { icon:"🙋", label:"Volunteer",     cls:"bg-indigo-500 bg-opacity-60 border-indigo-400 border-opacity-40 text-indigo-100" };''',
'''    ? { icon:"⚙️", label:"Administrator", cls:"bg-amber-500 bg-opacity-70 border-amber-400 border-opacity-40 text-amber-100", avatar:"bg-amber-400 text-amber-950", role:"text-amber-200" }
    : isRotaLead
    ? { icon:"🎯", label:"Rota Lead",     cls:"bg-emerald-500 bg-opacity-70 border-emerald-400 border-opacity-40 text-emerald-100", avatar:"bg-emerald-400 text-emerald-950", role:"text-emerald-200" }
    : isSecondary
    ? { icon:"🟣", label:"Secondary",     cls:"bg-violet-500 bg-opacity-70 border-violet-400 border-opacity-40 text-violet-100", avatar:"bg-violet-300 text-violet-950", role:"text-violet-200" }
    : { icon:"🙋", label:"Volunteer",     cls:"bg-indigo-500 bg-opacity-60 border-indigo-400 border-opacity-40 text-indigo-100", avatar:"bg-sky-300 text-sky-950", role:"text-sky-200" };
  const userName = currentUser?.name || "Admin";
  const initials = userName.trim().split(/\\s+/).slice(0, 2).map(w => w[0]).join("").toUpperCase();''')

sub('''            <div className="flex items-center gap-2 flex-shrink-0">
              {(isAdmin || isRotaLead) && <ActiveUsers users={onlineUsers} scope={isAdmin ? "admin" : "lead"}/>}
              <div className="text-right">
                <div className="text-xs md:text-sm font-bold text-white leading-tight">{roleBadge.icon} {currentUser?.name || "Admin"}</div>
                <span className={`text-xs font-semibold px-2 py-0.5 rounded-full border ${roleBadge.cls}`}>{roleBadge.label}</span>
              </div>
              <button onClick={logout} className="text-indigo-300 hover:text-white text-xs border border-indigo-500 rounded-lg px-2 py-1 ml-1">Out</button>
            </div>''',
'''            <div className="flex items-center gap-1.5 md:gap-2 flex-shrink-0">
              {(isAdmin || isRotaLead) && <ActiveUsers users={onlineUsers} scope={isAdmin ? "admin" : "lead"}/>}
              <div className="h-9 flex items-center gap-2 pl-1 pr-3 rounded-full bg-white/10 border border-white/20 min-w-0" title={userName + " · " + roleBadge.label}>
                <span className={"w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-extrabold flex-shrink-0 " + roleBadge.avatar}>{initials}</span>
                <span className="flex flex-col min-w-0 leading-none">
                  <span className="text-xs md:text-sm font-bold text-white truncate max-w-[5.5rem] sm:max-w-[9rem]">{userName}</span>
                  <span className={"text-[10px] md:text-[11px] font-semibold mt-0.5 truncate " + roleBadge.role}>{roleBadge.label}</span>
                </span>
              </div>
              <button onClick={logout} title="Sign out" aria-label="Sign out"
                className="h-9 w-9 flex items-center justify-center rounded-full bg-white/10 border border-white/20 text-indigo-100 hover:bg-white/20 hover:text-white flex-shrink-0">
                <svg viewBox="0 0 24 24" className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5"/><path d="M21 12H9"/></svg>
              </button>
            </div>''')

sub('''        className="flex items-center gap-1.5 text-xs font-semibold bg-indigo-800 bg-opacity-60 border border-indigo-500 rounded-full px-2.5 py-1 hover:bg-indigo-600 whitespace-nowrap">''',
    '''        className="h-9 flex items-center gap-1.5 text-xs md:text-sm font-semibold bg-white/10 border border-white/20 rounded-full px-3 hover:bg-white/20 whitespace-nowrap">''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
