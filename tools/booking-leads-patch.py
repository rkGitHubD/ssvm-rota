# Rota Leads take booking money at the temple: Rota → "Pooja Bookings" (accept / decline / mark paid). They may
# only save booking requests (rota-offers), so the admin's app copies accepted and paid bookings into
# Sponsorships and Donors whenever an admin has the app open (syncBookingSponsors also mirrors "paid").
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)

# sync: mirror the booking's paid state onto its sponsorship entry
sub('''    } else if (o.status !== "accepted" && o.status !== "pending" && has(o.id)) {''',
'''    } else if (o.status === "accepted" && has(o.id)) {
      // paid online = income on that entry; paid at the temple is counted on the Rota Report
      const pd = o.paid || null;
      list = list.map(a => ({ ...a, donations: (a.donations || []).map(d => {
        if (d.bookingId !== o.id) return d;
        const want = pd ? { bookingPaid: pd.method, amount: pd.method === "online" ? pd.amount : "0.00", pay: pd.method === "online" ? "online" : "cash", payStatus: "received", receivedOn: pd.on || "", receivedBy: pd.by || "" }
                        : { amount: "0.00" };
        const same = Object.keys(want).every(k => (d[k] || "") === (want[k] || "")) && (pd || !d.bookingPaid);
        if (same) return d;
        changed = true;
        const { bookingPaid: _b, ...rest } = d;
        return pd ? { ...d, ...want } : { ...rest, ...want }; }) }));
    } else if (o.status !== "accepted" && o.status !== "pending" && has(o.id)) {''')

# admin's app keeps Sponsorships / Donors in step with the bookings, wherever they are in the app
sub('''  const isApproved   = isAdmin || isRotaLead || isSecondary || (currentUser && currentUser.approved !== false);''',
'''  const isApproved   = isAdmin || isRotaLead || isSecondary || (currentUser && currentUser.approved !== false);
  // Bookings accepted or marked paid by Rota Leads reach Sponsorships and Donors through an admin's app
  useEffect(() => {
    if (!isAdmin || !generalOffers) return;
    const r = syncBookingSponsors(sponsorships, generalOffers, sevas, donors);
    if (!r) return;
    if (r.donors && r.donors !== donors) upDonors(r.donors);
    if (r.sponsorships !== sponsorships) upSponsorships(r.sponsorships);
    if (r.offers !== generalOffers) upGeneralOffers(r.offers);
  }, [isAdmin, generalOffers, sponsorships, sevas]);''')
sub('''  const rotaTabs = ["Rota Calendar","Rota Report","Requests"];''', '''  const rotaTabs = ["Rota Calendar","Rota Report","Requests","Pooja Bookings"];''')
i = s.index('''        {subTab==="Requests"     && canManage && <RequestsInbox''')
s = s[:i] + '''        {subTab==="Pooja Bookings" && canManage && <MDBookings generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} config={config} showToast={showToast} sponsorships={sponsorships} upSponsorships={upSponsorships} sevas={sevas} donors={donors} upDonors={upDonors} userName={(currentUser && currentUser.name) || ""} isAdmin={isAdmin}/>}
''' + s[i:]

# the bookings screen: only an admin writes Sponsorships / Donors
sub('''function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast, sponsorships=[], upSponsorships, sevas=[], donors, upDonors, userName="" }) {''',
    '''function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast, sponsorships=[], upSponsorships, sevas=[], donors, upDonors, userName="", isAdmin=true }) {
  if (!isAdmin) { upSponsorships = null; upDonors = null; }''')
sub('''    showToast(status === "accepted" ? "Booking accepted and added to Sponsorships — confirm with them on WhatsApp" : "Booking declined");''',
    '''    showToast(status === "accepted" ? (upSponsorships ? "Booking accepted and added to Sponsorships" : "Booking accepted") + " — confirm with them on WhatsApp" : "Booking declined");''')
sub('''"Feedback":"⭐","Book Pooja":"🪔"};''', '''"Feedback":"⭐","Book Pooja":"🪔","Pooja Bookings":"🪔"};''')
open(p, "w").write(s); print("ok")
