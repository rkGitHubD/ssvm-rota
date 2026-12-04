# Bookings are sponsors; gothram / nakshatram for sponsors and donors; Sankalpam
# details in the dashboard's WhatsApp reminder.
#
# - Accepting a Pooja booking adds a one-off sponsorship for its date under the
#   service (donation id "bk-<booking id>", bookingId, amount 0.00 until paid).
#   Pooja Bookings keeps this in step whenever it is open: accepted bookings get
#   one (once: booking.sponsorLinked), declined/cancelled ones lose it.
# - sponsorsOn(date, sponsorships, rotaSheets): one list per day from
#   sponsorships and services paid on Rota Sheets, one row per person and
#   service, with gothram/nakshatram. Used by the dashboard, Rota Sheet (new,
#   open, print) and the sheet form.
# - Sponsorship form: Phone, Email, Gothram, Nakshatram. Rota Sheet donations:
#   optional Gothram and Nakshatram, kept on the donor record.
# - Dashboard WhatsApp: a Sankalpam section (names, gothram, nakshatram; never
#   phone or email) asking the Rota Lead to include it.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:100])
    s = s.replace(old, new)

# ── Shared helpers (next to servicePaidOn) ───────────────────────────────────
sub('''const servicePaidOn = (sheets, date) => (sheets||[]).flatMap(sh => (sh.donationBook||{}).donors||[])
  .filter(d => d.serviceId && d.date === date)
  .map(d => ({ id: d.no+d.at, donor: d.name, area: d.purpose+" · service paid" }));''',
'''const servicePaidOn = (sheets, date) => (sheets||[]).flatMap(sh => (sh.donationBook||{}).donors||[])
  .filter(d => d.serviceId && d.date === date)
  .map(d => ({ id: d.no+d.at, donor: d.name, area: d.purpose+" · service paid", gothram: d.gothram||"", nakshatram: d.nakshatram||"" }));
// Everyone sponsoring `date` ("YYYY-MM-DD"): sponsorships (Pooja bookings included) and services
// paid on Rota Sheets. One row per person and item; gothram/nakshatram from whichever has them.
const sponsorsOn = (date, sponsorships, sheets) => {
  const out = [], byKey = {};
  const keyOf = x => (x.donor||"").trim().toLowerCase() + "|" + (x.area||"").replace(/ · service paid$/, "").trim().toLowerCase();
  const add = x => { const k = keyOf(x), had = byKey[k];
    if (had) { had.gothram = had.gothram || x.gothram || ""; had.nakshatram = had.nakshatram || x.nakshatram || ""; return; }
    byKey[k] = { ...x }; out.push(byKey[k]); };
  (sponsorships||[]).forEach(a => (a.donations||[]).forEach(d => { if ((d.rotaDates||[]).includes(date))
    add({ id: d.id, donor: d.donor || "", area: a.name, gothram: d.gothram || "", nakshatram: d.nakshatram || "" }); }));
  servicePaidOn(sheets, date).forEach(add);
  return out;
};
const sankalpamText = sp => [sp.gothram && "Gothram " + sp.gothram, sp.nakshatram && "Nakshatram " + sp.nakshatram].filter(Boolean).join(" · ");
const sponsorLabel = sp => (sp.donor ? sp.donor + " (" + sp.area + ")" : sp.area);''')

# Booking ↔ sponsorship
sub('''function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast }) {''',
'''// Accepted bookings are sponsors: one one-off sponsorship each, under the service booked.
// Returns { sponsorships, offers } with what changed, or null when nothing did.
function syncBookingSponsors(sponsorships, offers, sevas) {
  let list = sponsorships, offs = offers, changed = false;
  const has = id => list.some(a => (a.donations||[]).some(d => d.bookingId === id));
  offers.filter(isBooking).forEach(o => {
    if (o.status === "accepted" && !o.sponsorLinked) {
      if (!has(o.id)) {
        const sv = sevas.find(x => x.id === (o.item||{}).id);
        const name = (o.item||{}).name || "Pooja";
        let area = list.find(a => (sv && a.serviceId === sv.id) || a.name.toLowerCase() === name.toLowerCase());
        if (!area) { area = { id: uid(), name, notes: "", donations: [], ...(sv ? { serviceId: sv.id } : {}) }; list = [...list, area]; }
        const entry = { id: "bk-" + o.id, bookingId: o.id, donor: o.name || "", contact: o.phone || "", email: o.email || "",
          gothram: o.gothram || "", nakshatram: o.nakshatram || "", amount: "0.00", frequency: "one-off", rotaDates: [o.date],
          notes: "Pooja booking · " + (o.occasion || "") + ((o.item||{}).charge ? " · suggested £" + o.item.charge + ", paid on the day" : ""), budgetLinks: [] };
        list = list.map(a => a.id === area.id ? { ...a, donations: [...(a.donations||[]), entry] } : a);
      }
      offs = offs.map(x => x.id === o.id ? { ...x, sponsorLinked: true } : x);
      changed = true;
    } else if (o.status !== "accepted" && o.status !== "pending" && has(o.id)) {
      list = list.map(a => ({ ...a, donations: (a.donations||[]).filter(d => d.bookingId !== o.id) }));
      changed = true;
    }
  });
  return changed ? { sponsorships: list, offers: offs } : null;
}

function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast, sponsorships=[], upSponsorships, sevas=[] }) {
  // Keep the sponsorships in step with the bookings while this screen is open
  useEffect(() => {
    if (!upSponsorships) return;
    const r = syncBookingSponsors(sponsorships, generalOffers || [], sevas);
    if (!r) return;
    if (r.sponsorships !== sponsorships) upSponsorships(r.sponsorships);
    if (r.offers !== generalOffers) upGeneralOffers(r.offers);
  }, [generalOffers, sponsorships]);''')
sub('''    showToast(status === "accepted" ? "Booking accepted — confirm with them on WhatsApp" : "Booking declined");''',
    '''    showToast(status === "accepted" ? "Booking accepted and added to Sponsorships — confirm with them on WhatsApp" : "Booking declined");''')
sub('''{section==="bookings"    && <MDBookings     generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} config={config} showToast={showToast}/>}''',
    '''{section==="bookings"    && <MDBookings     generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} config={config} showToast={showToast} sponsorships={sponsorships} upSponsorships={upSponsorships} sevas={sevas}/>}''')

# ── Use sponsorsOn everywhere ────────────────────────────────────────────────
sub('''        const bookedSponsors = (sponsorships||[]).flatMap(area =>
          (area.donations||[])
            .filter(don => (don.rotaDates||[]).includes(nextDateStr))
            .map(don => ({ area: area.name, donor: don.donor, amount: don.amount }))
        ).concat(servicePaidOn(rotaSheets, nextDateStr));''',
'''        const bookedSponsors = sponsorsOn(nextDateStr, sponsorships, rotaSheets);''')

sub('''                  if (bookedSponsors.length>0) lines.push("🤝 *Sponsors:* "+bookedSponsors.map(function(sp){return sp.donor+" ("+sp.area+")";}).join(", "));
                  lines.push("");''',
'''                  if (bookedSponsors.length>0) {
                    // Sankalpam: names with gothram and nakshatram (never phone or email)
                    lines.push("");
                    lines.push("🤝 *Sponsors — for the Sankalpam*");
                    bookedSponsors.forEach(function(sp){ var g = sankalpamText(sp); lines.push("• "+(sp.donor||"—")+" — "+sp.area.replace(/ · service paid$/,"")+(g ? "\\n   "+g : "")); });
                    lines.push("");
                    lines.push("🙏 "+(lead ? "*"+lead+"*, please" : "Rota Lead, please")+" include these names"+(bookedSponsors.some(function(sp){return sankalpamText(sp);}) ? ", their gothram and nakshatram" : "")+" in the Sankalpam.");
                  }
                  lines.push("");''')

sub('''  const sponsors = [].concat(
    (sponsorships || []).flatMap(a => (a.donations || []).filter(d => (d.rotaDates || []).includes(s.date)).map(d => esc(d.donor) + " <i>(" + esc(a.name) + ")</i>")),
    servicePaidOn(rotaSheets, s.date).map(d => esc(d.donor) + " <i>(" + esc(d.area) + ")</i>"),
    s.sponsors ? [esc(s.sponsors)] : []);''',
'''  const linked = sponsorsOn(s.date, sponsorships, rotaSheets);
  const sponsors = linked.length
    ? linked.map(d => esc(d.donor) + " <i>(" + esc(d.area) + ")</i>" + (sankalpamText(d) ? " — " + esc(sankalpamText(d)) : ""))
    : (s.sponsors ? [esc(s.sponsors)] : []);''')

sub('''    var sponsorParts = [];
    (sponsorships||[]).forEach(function(area) {
      (area.donations||[]).forEach(function(don) {
        if ((don.rotaDates||[]).indexOf(slotDate) !== -1) {
          sponsorParts.push(don.donor ? don.donor + " (" + area.name + ")" : area.name);
        }
      });
    });
    const sponsorsText = sponsorParts.join(", ");''',
'''    const sponsorsText = sponsorsOn(slotDate, sponsorships, rotaSheets).map(sponsorLabel).join(", ");''')

sub('''  const liveSponsors = sh => (sponsorships||[]).flatMap(a => (a.donations||[]).filter(d => (d.rotaDates||[]).includes(sh.date)).map(d => d.donor ? d.donor + " (" + a.name + ")" : a.name))
    .concat(servicePaidOn(rotaSheets, sh.date).map(d => d.donor + " (" + d.area + ")")).join(", ");''',
'''  const liveSponsors = sh => sponsorsOn(sh.date, sponsorships, rotaSheets).map(sponsorLabel).join(", ");''')

sub('''                const activeSpons = (sponsorships||[]).flatMap(area =>
                  (area.donations||[])
                    .filter(don => (don.rotaDates||[]).includes(sheetDate))
                    .map(don => ({ id: don.id, donor: don.donor, area: area.name }))
                ).concat(servicePaidOn(rotaSheets, sheetDate));''',
'''                const activeSpons = sponsorsOn(sheetDate, sponsorships, rotaSheets);''')
sub('''                              <span key={sp.id} className="bg-amber-50 border border-amber-200 text-amber-800 text-xs px-2 py-1 rounded-lg font-medium">
                                {sp.donor} <span className="text-amber-500">· {sp.area}</span>
                              </span>''',
'''                              <span key={sp.id} className="bg-amber-50 border border-amber-200 text-amber-800 text-xs px-2 py-1 rounded-lg font-medium">
                                {sp.donor} <span className="text-amber-500">· {sp.area}</span>
                                {sankalpamText(sp) && <span className="block text-[11px] text-amber-700 font-normal">🙏 {sankalpamText(sp)}</span>}
                              </span>''')

# ── Sponsorship form: phone, email, gothram, nakshatram ──────────────────────
sub('''      <label className={lbl}>Phone or email<input value={f.contact||""} onChange={e=>setF({...f,contact:e.target.value})} placeholder="Optional" className={ic}/></label>''',
'''      <label className={lbl}>Phone<input value={f.contact||""} onChange={e=>setF({...f,contact:e.target.value})} inputMode="tel" placeholder="Optional" className={ic}/></label>
      <label className={lbl}>Email<input value={f.email||""} onChange={e=>setF({...f,email:e.target.value})} inputMode="email" placeholder="Optional" className={ic}/></label>
      <label className={lbl}>Gothram<input value={f.gothram||""} onChange={e=>setF({...f,gothram:e.target.value})} placeholder="For the Sankalpam (optional)" className={ic}/></label>
      <label className={lbl}>Nakshatram<input value={f.nakshatram||""} onChange={e=>setF({...f,nakshatram:e.target.value})} placeholder="For the Sankalpam (optional)" className={ic}/></label>''')
sub('''  const blank = { donor:"", contact:"", itemKey:"", newItem:"", amount:"",''',
    '''  const blank = { donor:"", contact:"", email:"", gothram:"", nakshatram:"", itemKey:"", newItem:"", amount:"",''')

# ── Rota Sheet donations: gothram, nakshatram ────────────────────────────────
sub('''const NO_DONATION = { ...NO_ORDER, perAmount:"", orderName:"", orderContact:"",''',
    '''const NO_DONATION = { ...NO_ORDER, perAmount:"", orderName:"", orderContact:"", orderGothram:"", orderNakshatram:"",''')
sub('''const addDonor = (db, no) => [...(db.donors||[]), { no, name:(db.orderName||"").trim(), contact:(db.orderContact||"").trim(),''',
    '''const addDonor = (db, no) => [...(db.donors||[]), { no, name:(db.orderName||"").trim(), contact:(db.orderContact||"").trim(),
  ...((db.orderGothram||"").trim() ? { gothram:db.orderGothram.trim() } : {}), ...((db.orderNakshatram||"").trim() ? { nakshatram:db.orderNakshatram.trim() } : {}),''')
sub('''donor={{name:db.orderName, contact:db.orderContact}}''',
    '''donor={{name:db.orderName, contact:db.orderContact, gothram:db.orderGothram, nakshatram:db.orderNakshatram}} sankalpam''', 2)
sub('''          {props.giftAid && !props.serviceId && (
            <GiftAidFields''', '''          {props.sankalpam && (
            <div className="grid grid-cols-2 gap-1.5">
              <input value={donor.gothram||""} onChange={function(e){onDonor("orderGothram",e.target.value);}} disabled={isClosed||open}
                placeholder="Gothram (optional)" className="w-full min-w-0 border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-emerald-300 disabled:bg-slate-100"/>
              <input value={donor.nakshatram||""} onChange={function(e){onDonor("orderNakshatram",e.target.value);}} disabled={isClosed||open}
                placeholder="Nakshatram (optional)" className="w-full min-w-0 border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-emerald-300 disabled:bg-slate-100"/>
            </div>
          )}
          {props.giftAid && !props.serviceId && (
            <GiftAidFields''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
