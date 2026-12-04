# Book Pooja offers the temple's services only (no General donation, no
# sponsorship items). Older bookings of other kinds still show as before.
# Dashboard: "Needs attention" counts rota days in the next 3 months with no sponsor.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, new)

# ── Book Pooja ──
sub('''  // What can be booked: the services (with their suggested donation) and the sponsorship areas
  const items = [
    { key:"g:general", kind:"general", id:"general", name:"General donation", charge:"" },
    ...sevas.map(sv => ({ key:"s:"+sv.id, kind:"service", id:sv.id, name:sv.name, charge:sv.charge })),
    ...sponsorships.filter(a => a.name).map(a => ({ key:"p:"+a.id, kind:"sponsorship", id:a.id, name:a.name, charge:"" })),
  ];''', '''  // What can be booked: the temple's services, with their suggested donation
  const items = sevas.filter(sv => sv.name).map(sv => ({ key:"s:"+sv.id, kind:"service", id:sv.id, name:sv.name, charge:sv.charge }));''')
sub('''const problem = !item ? "Choose a service or sponsorship" :''', '''const problem = !item ? "Choose a service" :''')
sub('''<p className="text-sm text-slate-500 mt-0.5">Ask for a pooja or sponsorship on a special day. The temple will confirm your booking.</p>''',
    '''<p className="text-sm text-slate-500 mt-0.5">Ask for a pooja on a special day. The temple will confirm your booking.</p>''')
sub('''          <label className={lbl+" sm:col-span-2"}>Service or sponsorship *
            <select value={f.itemKey} onChange={e=>setF({...f,itemKey:e.target.value})} className={ic}>
              <option value="">Choose…</option>
              <option value="g:general">🙏 General donation (any amount)</option>
              {sevas.length > 0 && <optgroup label="Services">{items.filter(i=>i.kind==="service").map(i => <option key={i.key} value={i.key}>{i.name}{i.charge ? " — £"+i.charge : ""}</option>)}</optgroup>}
              {items.some(i=>i.kind==="sponsorship") && <optgroup label="Sponsorships">{items.filter(i=>i.kind==="sponsorship").map(i => <option key={i.key} value={i.key}>{i.name}</option>)}</optgroup>}
            </select></label>''', '''          <label className={lbl+" sm:col-span-2"}>Service *
            <select value={f.itemKey} onChange={e=>setF({...f,itemKey:e.target.value})} className={ic}>
              <option value="">Choose…</option>
              {items.map(i => <option key={i.key} value={i.key}>{i.name}{i.charge ? " — £"+i.charge : ""}</option>)}
            </select></label>''')

# ── Dashboard: rota days with no sponsor (next 3 months) ──
sub('''  const attention = [''', '''  // Rota days (one per date) in the next 3 months with no sponsor booked or service paid
  const sponsoredDays = new Set(sponsorships.flatMap(a => (a.donations||[]).flatMap(d => [...(d.rotaDates||[]), ...sponsorDates(d)])));
  const upcomingDays = [...new Set(upcoming.map(s => ymdOf(s.date)))];
  const unsponsored = upcomingDays.filter(day => !sponsoredDays.has(day) && servicePaidOn(rotaSheets, day).length === 0).length;
  const attention = [''')
sub('''    { n:noPrasadham,     icon:"🍛",''', '''    { n:unsponsored,     icon:"🤝", one:"rota day without a sponsor in the next 3 months", many:"rota days without a sponsor in the next 3 months", go:()=>openMD("sponsorships") },
    { n:noPrasadham,     icon:"🍛",''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
