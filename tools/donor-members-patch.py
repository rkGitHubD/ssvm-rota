# Donors: members are donors too. "Add members" puts every approved member in the donor list with no
# duplicates: a donor who matches a member (name first, then phone or email) takes the member's name
# (the old spelling is kept as aka, and standing orders/sponsorships follow); donors matching the same
# member are merged. 👥 tag + Members filter. Title, search and headings stay at the top when scrolling.
import sys, os
HELPER = r'''
// Members are donors too: the donor list with every approved member in it, no duplicates.
// A donor matching a member (by name, then by phone or email) takes the member's name.
function memberSync(donors, members) {
  const ok = (members || []).filter(m => (m.name || "").trim() && m.approved !== false && m.approved !== "rejected");
  let list = (donors || []).slice(); const renames = [], claimed = new Set(); let added = 0, merged = 0, touched = 0;
  const byName = (d, n) => [d.name].concat(d.aka || []).some(x => donorKeyOf(x) === donorKeyOf(n));
  const byContact = (d, m) => (contactKey(m.phone) && contactKey(d.contact) === contactKey(m.phone)) || (contactKey(m.email) && contactKey(d.email) === contactKey(m.email));
  const hits = {};
  ok.forEach(m => { hits[m.id] = list.filter(d => byName(d, m.name)); hits[m.id].forEach(d => claimed.add(d)); });
  ok.forEach(m => { if (!hits[m.id].length) { hits[m.id] = list.filter(d => !claimed.has(d) && byContact(d, m)); hits[m.id].forEach(d => claimed.add(d)); } });
  ok.forEach(m => { const name = m.name.trim(), hit = hits[m.id];
    if (!hit.length) { list.push({ id: uid(), name, ...(m.phone ? { contact: m.phone.trim() } : {}), ...(m.email ? { email: m.email.trim() } : {}) }); added++; return; }
    const [keep, ...rest] = hit;
    if (!rest.length && keep.name === name && (keep.contact || !m.phone) && (keep.email || !m.email)) return;
    const rec = { ...keep }; touched++;
    rest.forEach(r => Object.keys(r).forEach(k => { const v = rec[k]; if (v === undefined || v === "" || (Array.isArray(v) && !v.length)) rec[k] = r[k]; }));
    hit.forEach(d => { if (d.name !== name) renames.push({ from: d.name, to: name }); });
    rec.aka = [...new Set(hit.flatMap(d => [d.name].concat(d.aka || [])))].filter(n => donorKeyOf(n) !== donorKeyOf(name));
    if (!rec.aka.length) delete rec.aka;
    rec.name = name; if (!rec.contact && m.phone) rec.contact = m.phone.trim(); if (!rec.email && m.email) rec.email = m.email.trim();
    list = list.filter(d => !rest.includes(d)).map(d => d === keep ? rec : d); merged += rest.length; });
  return { donors: list.sort((a, b) => a.name.localeCompare(b.name)), renames, added, merged, changed: added + touched > 0 };
}
'''
def run(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''// Temple Admin → 🧾 Donors: a plain list''', HELPER.lstrip() + '''
// Temple Admin → 🧾 Donors: a plain list''')
    sub('''function MDDonors({ donors = [], upDonors, sponsorships = [], upSponsorships, standingOrders = [], upStandingOrders, showToast }) {''',
        '''function MDDonors({ donors = [], upDonors, sponsorships = [], upSponsorships, standingOrders = [], upStandingOrders, showToast, members = [] }) {''')
    sub('''  const find = donorIndex(donors);''', '''  const find = donorIndex(donors);
  const okMembers = members.filter(m => (m.name || "").trim() && m.approved !== false && m.approved !== "rejected");
  const memberIx = donorIndex(okMembers.map(m => ({ ...m, contact: m.phone })));
  const isMember = d => okMembers.some(m => donorKeyOf(m.name) === donorKeyOf(d.name));
  const sync = memberSync(donors, members);
  const pendingMembers = okMembers.filter(m => !donors.some(d => donorKeyOf(d.name) === donorKeyOf(m.name))).length;
  const applySync = () => {
    upDonors(sync.donors);
    const to = {}; sync.renames.forEach(r => { to[donorKeyOf(r.from)] = r.to; });
    const ren = n => to[donorKeyOf(n)];
    if (upSponsorships && sponsorships.some(a => (a.donations || []).some(d => ren(d.donor))))
      upSponsorships(sponsorships.map(a => ({ ...a, donations: (a.donations || []).map(d => ren(d.donor) ? { ...d, donor: ren(d.donor) } : d) })));
    if (upStandingOrders && standingOrders.some(o => ren(o.name))) upStandingOrders(standingOrders.map(o => ren(o.name) ? { ...o, name: ren(o.name) } : o));
    showToast([sync.added ? sync.added + " member" + (sync.added === 1 ? "" : "s") + " added" : "", sync.renames.length ? sync.renames.length + " renamed to their member name" : "",
      sync.merged ? sync.merged + " duplicate" + (sync.merged === 1 ? "" : "s") + " merged" : ""].filter(Boolean).join(" · ") || "Donor list up to date");
  };
  // the app header stays at the top; the list headings sit just under it
  const [top, setTop] = useState(0);
  useEffect(() => { const f = () => { const h = document.querySelector("header"); setTop(h && getComputedStyle(h).position === "sticky" ? h.offsetHeight : 0); };
    f(); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, []);''')
    sub('''&& (!filter || (filter === "so" ? so[keyOf(d)]''', '''&& (!filter || (filter === "member" ? isMember(d) : filter === "so" ? so[keyOf(d)]''')
    sub('''  const nSo = donors.filter(d => so[keyOf(d)]).length, nSp = donors.filter(d => sp[keyOf(d)]).length;''',
        '''  const nSo = donors.filter(d => so[keyOf(d)]).length, nSp = donors.filter(d => sp[keyOf(d)]).length, nMem = donors.filter(isMember).length;''')
    sub('''      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-3 sm:p-4 space-y-3">
        <div className="flex items-center gap-2 flex-wrap">
          <h2 className="font-bold text-slate-800 flex-1">🧾 Donors <span className="text-xs font-normal text-slate-500">· {donors.length} · {nSo} on standing orders · {nSp} sponsoring</span></h2>''',
        '''      {sync.changed && (
        <div className="bg-sky-50 border border-sky-200 rounded-2xl p-3 flex items-center gap-2 flex-wrap">
          <div className="flex-1 min-w-[12rem] text-xs text-sky-900"><b>👥 Members are donors too.</b> {pendingMembers ? pendingMembers + " member" + (pendingMembers === 1 ? " isn't" : "s aren't") + " in the donor list yet. " : ""}
            {sync.renames.length ? sync.renames.length + " donor" + (sync.renames.length === 1 ? "" : "s") + " will take their member name (" + sync.renames.slice(0, 3).map(r => r.from + " → " + r.to).join(", ") + (sync.renames.length > 3 ? "…" : "") + "). " : ""}
            {sync.merged ? sync.merged + " duplicate" + (sync.merged === 1 ? "" : "s") + " will be merged. " : ""}No one is added twice.</div>
          <button onClick={applySync} className="bg-sky-600 hover:bg-sky-700 text-white px-3 py-2 rounded-xl text-xs font-bold">Add members</button>
        </div>)}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm px-3 pb-3 sm:px-4 sm:pb-4">
        <div className="sticky z-20 bg-white pt-3 sm:pt-4 space-y-2" style={{ top }}>
        <div className="flex items-center gap-2 flex-wrap">
          <h2 className="font-bold text-slate-800 flex-1">🧾 Donors <span className="text-xs font-normal text-slate-500">· {donors.length} · {nMem} members · {nSo} on standing orders · {nSp} sponsoring</span></h2>''')
    sub('''        {form && !form.id && editor}
        <div className="flex gap-2">''', '''        <div className="flex gap-2">''')
    sub('''<option value="">All</option><option value="so">Standing order</option>''', '''<option value="">All</option><option value="member">Members</option><option value="so">Standing order</option>''')
    sub('''        <div>
          <div className="grid grid-cols-[1fr,4.5rem,4.5rem] items-end text-[10px] font-bold uppercase tracking-wide text-slate-500 border-b border-slate-200 pb-1.5 px-1">
            <span>Donor</span><span className="text-center leading-tight">Standing order</span><span className="text-center">Sponsor</span></div>''',
        '''          <div className="grid grid-cols-[1fr,4.5rem,4.5rem] items-end text-[10px] font-bold uppercase tracking-wide text-slate-500 border-b border-slate-200 pb-1.5 px-1">
            <span>Donor</span><span className="text-center leading-tight">Standing order</span><span className="text-center">Sponsor</span></div>
        </div>
        {form && !form.id && <div className="pt-2">{editor}</div>}
        <div>''')
    sub('''<span className="block text-sm font-semibold text-slate-800 truncate">{d.name}</span>''',
        '''<span className="block text-sm font-semibold text-slate-800 truncate">{d.name}{isMember(d) && <span className="ml-1.5 text-[10px]" title="Member">👥</span>}</span>''')
    open(p, "w").write(s)
for p in ["Index.html", os.path.join(os.path.dirname(__file__), "donor-master.jsx")]: run(p)
s = open("Index.html").read(); o = '{section==="donors"       && <MDDonors donors={donors}'
assert s.count(o) == 1; open("Index.html", "w").write(s.replace(o, '{section==="donors"       && <MDDonors members={members} donors={donors}'))
print("ok")
