# My Requests: every section folds and starts closed. Fold is a shared card
# with a header button (icon, title, red "needs action" badge, grey total,
# Show/Hide), so members still see what needs them while it is folded.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, new)

FOLD = '''// A card with a header that shows or hides its contents; starts closed.
// alert = red badge (things needing action), total = grey count.
function Fold({ icon, title, alert=0, total=0, children }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm">
      <button onClick={()=>setOpen(!open)} className="w-full flex items-center gap-2 p-4 text-left">
        <span className="text-xl">{icon}</span>
        <span className="font-bold text-slate-800 text-sm flex-1">{title}</span>
        {alert > 0 && <span className="bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-full">{alert}</span>}
        {total > 0 && <span className="bg-slate-100 text-slate-600 text-xs font-semibold px-2 py-0.5 rounded-full">{total}</span>}
        <span className={"text-xs font-bold px-3 py-1.5 rounded-lg whitespace-nowrap "+(open?"bg-slate-100 text-slate-600":"bg-indigo-600 text-white")}>{open ? "Hide ▲" : "Show ▼"}</span>
      </button>
      {open && <div className="px-4 pb-4 space-y-3">{children}</div>}
    </div>
  );
}

function AgreeMyWeeks('''
sub('function AgreeMyWeeks(', FOLD)

# Confirm weeks
sub('''  return (
    <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 space-y-3">
      <div className="flex items-start gap-3">
        <span className="text-2xl">🗓</span>''',
'''  return (
    <Fold icon="🗓" title="Please confirm your rota weeks" alert={weeks.length}>
    <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 space-y-3">
      <div className="flex items-start gap-3">
        <span className="text-2xl">🗓</span>''')
sub('''            <button onClick={()=>agree([w])} className="text-xs bg-emerald-50 border border-emerald-200 text-emerald-700 px-3 py-1 rounded-lg font-semibold">✓ I agree</button>
          </div>
        ))}
      </div>
    </div>
  );''', '''            <button onClick={()=>agree([w])} className="text-xs bg-emerald-50 border border-emerald-200 text-emerald-700 px-3 py-1 rounded-lg font-semibold">✓ I agree</button>
          </div>
        ))}
      </div>
    </div>
    </Fold>
  );''')

# Swap form: needs its closing tag found by structure, so wrap via markers
i = s.index('function SwapRequestForm(')
j = s.index('\n}\n', i)
body = s[i:j]
old_open = '''  return (
    <div className="bg-gradient-to-br from-violet-50 to-indigo-50 border border-violet-200 rounded-2xl p-5 space-y-3">'''
assert body.count(old_open) == 1
body = body.replace(old_open, '''  return (
    <Fold icon="🔁" title="Ask to swap a week" total={mine.filter(o => o.status === "pending").length}>
    <div className="bg-gradient-to-br from-violet-50 to-indigo-50 border border-violet-200 rounded-2xl p-5 space-y-3">''')
assert body.rstrip().endswith('''    </div>
  );'''), body[-200:]
body = body.rstrip()[:-len('''    </div>
  );''')] + '''    </div>
    </Fold>
  );'''
s = s[:i] + body + s[j:]

# Help wanted
sub('''        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">🙌 Help Wanted — respond below</h3>
            <span className="bg-red-100 text-red-600 text-xs font-bold px-2 py-0.5 rounded-full">{openRequests.length}</span>
          </div>
          {openRequests.map(item => (
            <VolOpenCard key={item.slotKey+item.actId} item={item} onRespond={respond}/>
          ))}
        </div>''', '''        <Fold icon="🙌" title="Help Wanted — respond below" alert={openRequests.length}>
          {openRequests.map(item => (
            <VolOpenCard key={item.slotKey+item.actId} item={item} onRespond={respond}/>
          ))}
        </Fold>''')

# Availability
sub('''      <div className="bg-gradient-to-br from-indigo-50 to-violet-50 border border-indigo-200 rounded-2xl p-5">
        <div className="flex items-start gap-3 mb-3">
          <span className="text-2xl">🙋</span>''', '''      <Fold icon="🙋" title="Let the team know you are available">
      <div className="bg-gradient-to-br from-indigo-50 to-violet-50 border border-indigo-200 rounded-2xl p-5">
        <div className="flex items-start gap-3 mb-3">
          <span className="text-2xl">🙋</span>''')
sub('''          Send Availability Message
        </button>
      </div>''', '''          Send Availability Message
        </button>
      </div>
      </Fold>''')

# My submissions
sub('''      {allMyItems.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center justify-between gap-2 flex-wrap">
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">📋 My Submissions & Messages</h3>''',
'''      {allMyItems.length > 0 && (
        <Fold icon="📋" title="My Submissions & Messages" alert={totalNeedsReply} total={allMyItems.length}>
        <div className="space-y-3">
          <div className="flex items-center justify-between gap-2 flex-wrap">''')
sub('''            })}
          </div>
        </div>
      )}

      {/* Empty state */}''', '''            })}
          </div>
        </div>
        </Fold>
      )}

      {/* Empty state */}''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
