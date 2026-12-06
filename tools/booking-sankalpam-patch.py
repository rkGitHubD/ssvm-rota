# Book a Pooja: family Sankalpam details captured at booking (first point of entry), with
# "keep for future bookings" ticked by default; accepted bookings update the donor's record.
# Admin sponsorship form gets the same tick. Pooja items collection defaults to CB.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)

# ── Book a Pooja form ──
sub('''name: me.name || currentUser.name || "", phone: me.phone || "", email: me.email || "", gothram:"", nakshatram:"", notes:"" };''',
'''name: me.name || currentUser.name || "", phone: me.phone || "", email: me.email || "", gothram:"", nakshatram:"", family:[], keep:true, notes:"",
    // their saved details: from the donor list, else their last booking that was kept
    ...(() => { const d = donorFind(me.name || currentUser.name || "");
      const last = (generalOffers||[]).filter(o => isBooking(o) && o.memberId === currentUser.memberId && o.keepDetails !== false && (o.gothram || o.nakshatram || cleanFamily(o.family).length)).slice(-1)[0];
      const src = d && (d.gothram || d.nakshatram || cleanFamily(d.family).length) ? d : last;
      return src ? { gothram: src.gothram || "", nakshatram: src.nakshatram || "", family: cleanFamily(src.family) } : {}; })() };''')
sub('''      gothram:f.gothram.trim(), nakshatram:f.nakshatram.trim(),
      notes:f.notes.trim(), status:"pending", createdAt:new Date().toISOString() }]);''',
'''      gothram:f.gothram.trim(), nakshatram:f.nakshatram.trim(), family:cleanFamily(f.family), keepDetails:f.keep !== false,
      notes:f.notes.trim(), status:"pending", createdAt:new Date().toISOString() }]);''')
sub('''          <label className={lbl}>Nakshatram (optional)<input value={f.nakshatram} onChange={e=>setF({...f,nakshatram:e.target.value})} className={ic}/></label>
          <label className={lbl+" sm:col-span-2"}>Anything else (optional)<textarea rows={2} value={f.notes} onChange={e=>setF({...f,notes:e.target.value})} placeholder="Names to include in the sankalpam, timing…" className={ic+" resize-none"}/></label>''',
'''          <label className={lbl}>Nakshatram (optional)<input value={f.nakshatram} onChange={e=>setF({...f,nakshatram:e.target.value})} className={ic}/></label>
          <div className="sm:col-span-2 bg-orange-50 border border-orange-200 rounded-xl p-3 space-y-2">
            <div className={lbl}>🙏 Family for the Sankalpam <span className="font-normal text-slate-500">(optional)</span></div>
            <FamilyRows family={f.family || []} onChange={v => setF({ ...f, family: v })} ic={ic}/>
            <label className="flex items-start gap-2 text-xs text-slate-700 cursor-pointer">
              <input type="checkbox" checked={f.keep !== false} onChange={e => setF({ ...f, keep: e.target.checked })} className="mt-0.5 w-4 h-4 accent-orange-500"/>
              <span><b>Keep these Sankalpam details for future bookings</b><span className="block text-slate-500">Untick to use them for this booking only.</span></span>
            </label>
          </div>
          <label className={lbl+" sm:col-span-2"}>Anything else (optional)<textarea rows={2} value={f.notes} onChange={e=>setF({...f,notes:e.target.value})} placeholder="Timing, anything the temple should know…" className={ic+" resize-none"}/></label>''')
sub('''            {(f.gothram || f.nakshatram) && <div>{f.gothram && "Gothram: "+f.gothram}{f.gothram && f.nakshatram && " · "}{f.nakshatram && "Nakshatram: "+f.nakshatram}</div>}
            {f.notes && <div className="text-slate-500 italic">"{f.notes}"</div>}''',
'''            {(f.gothram || f.nakshatram) && <div>{f.gothram && "Gothram: "+f.gothram}{f.gothram && f.nakshatram && " · "}{f.nakshatram && "Nakshatram: "+f.nakshatram}</div>}
            {familyText(f.family) && <div>Family: {familyText(f.family)}</div>}
            {(f.gothram || f.nakshatram || familyText(f.family)) && <div className="text-xs text-slate-500">{f.keep !== false ? "✓ Kept for future bookings" : "For this booking only"}</div>}
            {f.notes && <div className="text-slate-500 italic">"{f.notes}"</div>}''')

# ── Admin bookings: show family; accepting updates the donor's record ──
sub('''          {(o.gothram || o.nakshatram) && <div className="text-xs text-slate-500">{o.gothram && "Gothram: "+o.gothram}{o.gothram && o.nakshatram && " · "}{o.nakshatram && "Nakshatram: "+o.nakshatram}</div>}
          {o.notes && <div className="text-xs text-slate-500 italic">"{o.notes}"</div>}''',
'''          {(o.gothram || o.nakshatram) && <div className="text-xs text-slate-500">{o.gothram && "Gothram: "+o.gothram}{o.gothram && o.nakshatram && " · "}{o.nakshatram && "Nakshatram: "+o.nakshatram}</div>}
          {familyText(o.family) && <div className="text-xs text-slate-500">Family: {familyText(o.family)}</div>}
          {(o.gothram || o.nakshatram || familyText(o.family)) && <div className="text-[11px] text-slate-400">{o.keepDetails === false ? "Sankalpam details for this booking only" : "Sankalpam details kept with the donor when accepted"}</div>}
          {o.notes && <div className="text-xs text-slate-500 italic">"{o.notes}"</div>}''')
sub('''function syncBookingSponsors(sponsorships, offers, sevas) {
  let list = sponsorships, offs = offers, changed = false;''',
'''// Keep a donor's details (latest wins) in the donor list
function donorsWith(donors, rec) {
  const name = (rec.name || "").trim(); if (!name) return donors;
  const det = Object.fromEntries(Object.entries({ contact: (rec.contact||"").trim(), email: (rec.email||"").trim(), gothram: (rec.gothram||"").trim(),
    nakshatram: (rec.nakshatram||"").trim(), family: cleanFamily(rec.family) }).filter(([, v]) => Array.isArray(v) ? v.length : v));
  const have = donors.find(d => donorKeyOf(d.name) === donorKeyOf(name));
  if (!have) return [...donors, { id: uid(), name, ...det }].sort((x, y) => x.name.localeCompare(y.name));
  if (!Object.entries(det).some(([k, v]) => JSON.stringify(v) !== JSON.stringify(have[k]))) return donors;
  return donors.map(d => d === have ? { ...d, ...det } : d);
}
function syncBookingSponsors(sponsorships, offers, sevas, donors) {
  let list = sponsorships, offs = offers, changed = false, dn = donors;''')
sub('''          gothram: o.gothram || "", nakshatram: o.nakshatram || "", amount: "0.00", frequency: "one-off", rotaDates: [o.date],''',
'''          gothram: o.gothram || "", nakshatram: o.nakshatram || "", family: cleanFamily(o.family), ...(o.keepDetails === false ? { keepDetails: false } : {}),
          amount: "0.00", frequency: "one-off", rotaDates: [o.date],''')
sub('''        list = list.map(a => a.id === area.id ? { ...a, donations: [...(a.donations||[]), entry] } : a);
      }''',
'''        list = list.map(a => a.id === area.id ? { ...a, donations: [...(a.donations||[]), entry] } : a);
        if (dn) dn = donorsWith(dn, o.keepDetails === false ? { name: o.name, contact: o.phone, email: o.email }
          : { name: o.name, contact: o.phone, email: o.email, gothram: o.gothram, nakshatram: o.nakshatram, family: o.family });
      }''')
sub('''  return changed ? { sponsorships: list, offers: offs } : null;''',
'''  return changed ? { sponsorships: list, offers: offs, donors: dn } : null;''')
sub('''function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast, sponsorships=[], upSponsorships, sevas=[] }) {''',
'''function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast, sponsorships=[], upSponsorships, sevas=[], donors, upDonors }) {''')
sub('''    const r = syncBookingSponsors(sponsorships, generalOffers || [], sevas);
    if (!r) return;''',
'''    const r = syncBookingSponsors(sponsorships, generalOffers || [], sevas, upDonors ? donors || [] : null);
    if (!r) return;
    if (upDonors && r.donors && r.donors !== donors) upDonors(r.donors);''')
sub('''sponsorships={sponsorships} upSponsorships={upSponsorships} sevas={sevas}/>}''',
'''sponsorships={sponsorships} upSponsorships={upSponsorships} sevas={sevas} donors={donors} upDonors={upDonors}/>}''')

# ── Admin sponsorship form: same tick ──
sub('''        <FamilyRows family={f.family || []} onChange={v => setF({ ...f, family: v })} ic={ic}/></div>''',
'''        <FamilyRows family={f.family || []} onChange={v => setF({ ...f, family: v })} ic={ic}/>
        <label className="mt-2 flex items-center gap-2 text-xs text-slate-700 font-normal cursor-pointer">
          <input type="checkbox" checked={f.keepDetails !== false} onChange={e => setF({ ...f, keepDetails: e.target.checked })} className="w-4 h-4 accent-indigo-600"/>
          Keep these Sankalpam details for future (untick for this sponsorship only)</label></div>''')
sub('''<div className={lbl + " mb-1"}>Family for the Sankalpam <span className="font-normal text-slate-400">— kept with the donor for next time</span></div>''',
'''<div className={lbl + " mb-1"}>Family for the Sankalpam</div>''')
sub('''      nakshatram: (rec.nakshatram||"").trim(), family: cleanFamily(rec.family) }).filter(([, v]) => Array.isArray(v) ? v.length : v));
    if (!have)''',
'''      nakshatram: (rec.nakshatram||"").trim(), family: cleanFamily(rec.family) }).filter(([k, v]) => (Array.isArray(v) ? v.length : v)
      && (rec.keepDetails !== false || !["gothram", "nakshatram", "family"].includes(k))));
    if (!have)''')

# ── Pooja items collection: CB unless changed ──
sub('''const poojaItemsText = (r, nameOf) => { r = r || {}; const by = r.poojaItemsBy;''',
'''const poojaItemsText = (r, nameOf) => { r = r || {}; const by = r.poojaItemsBy || "cb";''')
sub('''              <select value={local.poojaItemsBy||""} onChange={e=>setLocal({...local,poojaItemsBy:e.target.value})}
                className="w-full border border-slate-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white">
                <option value="">— Not set</option>''',
'''              <select value={local.poojaItemsBy||"cb"} onChange={e=>setLocal({...local,poojaItemsBy:e.target.value})}
                className="w-full border border-slate-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white">''')
sub('''              {local.poojaItemsBy && local.poojaItemsBy !== "other" && (''', '''              {local.poojaItemsBy !== "other" && (''')
open(p, "w").write(s)
print("ok")
