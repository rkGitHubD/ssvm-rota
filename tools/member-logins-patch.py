# Members screen (admins): a tag on each member showing whether they have
# signed in to the app — "✓ Signed in · 3 Dec" or "Not signed in yet" — and a
# "N signed in" count in the header. Data: rota_member_logins
# (supabase/member-logins.sql). Before that SQL is run, no tags show.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:90]
    s = s.replace(old, new)

sub('''  const [listOpen, setListOpen] = useState(false);
  const [formOpen, setFormOpen] = useState(false);''',
'''  const [listOpen, setListOpen] = useState(false);
  const [formOpen, setFormOpen] = useState(false);
  // Who has signed in to the app (admins only; null until loaded or if not set up)
  const [logins, setLogins] = useState(null);
  useEffect(() => {
    if (!listOpen || !isConfigured() || !DB.token) return;
    let gone = false;
    DB.rpc("rota_member_logins", { p_token: DB.token })
      .then(res => { if (!gone && res && res.logins) setLogins(res.logins); })
      .catch(() => {});
    return () => { gone = true; };
  }, [listOpen]);
  const whenShort = iso => {
    const d = new Date(iso); if (isNaN(d)) return "";
    const days = Math.floor((new Date().setHours(0,0,0,0) - new Date(d).setHours(0,0,0,0)) / 86400000);
    return days <= 0 ? "today" : days === 1 ? "yesterday" : d.toLocaleDateString("en-GB", { day:"numeric", month:"short", year: d.getFullYear() === new Date().getFullYear() ? undefined : "numeric" });
  };
  const signedInCount = logins ? members.filter(m => logins[m.id]).length : 0;''')

sub('''          <span className="text-xs bg-slate-100 text-slate-700 px-2 py-1 rounded-lg font-semibold whitespace-nowrap">{members.length} total</span>''',
'''          <span className="text-xs bg-slate-100 text-slate-700 px-2 py-1 rounded-lg font-semibold whitespace-nowrap">{members.length} total</span>
          {logins && <span className="text-xs bg-emerald-50 text-emerald-700 px-2 py-1 rounded-lg font-semibold whitespace-nowrap">✓ {signedInCount} signed in</span>}''')

sub('''                  <div className="font-semibold text-slate-800 text-sm">{m.name}</div>
                  {(m.phone || m.email) && <div''',
'''                  <div className="font-semibold text-slate-800 text-sm flex items-center gap-1.5 flex-wrap">{m.name}
                    {logins && (logins[m.id]
                      ? <span title={"First signed in " + new Date(logins[m.id].first).toLocaleString("en-GB") + " · last " + new Date(logins[m.id].last).toLocaleString("en-GB")}
                          className="text-[11px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-1.5 py-0.5 rounded-full font-semibold whitespace-nowrap">✓ Signed in · {whenShort(logins[m.id].seen || logins[m.id].last)}</span>
                      : <span className="text-[11px] bg-slate-100 text-slate-500 border border-slate-200 px-1.5 py-0.5 rounded-full font-semibold whitespace-nowrap">Not signed in yet</span>)}
                  </div>
                  {(m.phone || m.email) && <div''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
