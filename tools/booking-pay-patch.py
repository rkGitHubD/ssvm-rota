# Book Pooja: "How will you pay?" — Cash or card at the temple / Online (bank transfer, with the bank details from
# Settings). Saved as booking.payMethod ("temple" | "online"); shown on the review, My bookings, the admin's
# Pooja Bookings list and in the WhatsApp confirmation.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)

sub('''const isBooking = o => o && o.type === "booking";''', '''const isBooking = o => o && o.type === "booking";
const BOOK_PAY = { temple: "💵 Cash or card at the temple", online: "🌐 Online (bank transfer)" };
// The bank details box shown when someone chooses to pay online
function BankBox({ config = {}, who = "" }) {
  const b = orgBank(config);
  return b ? <div className="text-sm bg-sky-50 border border-sky-200 rounded-lg px-3 py-2 text-sky-900 space-y-0.5">
      <div className="font-bold">🏦 Pay by bank transfer</div>
      {config.bankAccountName && <div>Account name: <b>{config.bankAccountName}</b></div>}
      {config.bankName && <div>Bank: {config.bankName}</div>}
      {config.bankSortCode && <div>Sort code: <b>{config.bankSortCode}</b></div>}
      {config.bankAccountNo && <div>Account number: <b>{config.bankAccountNo}</b></div>}
      <div className="text-xs text-sky-700">Reference: {who ? <b>{who}</b> : "your name"} and the pooja date.</div></div>
    : <div className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-slate-600">The temple will send you the bank details when it confirms your booking.</div>;
}''')
# form state + check
sub('''  const blank = { itemKey:"", date:"", occasion:"", occasionOther:"", amount:"",''', '''  const blank = { itemKey:"", payMethod:"", date:"", occasion:"", occasionOther:"", amount:"",''')
sub('''    : (!occasion && !general) ? "Tell us the occasion" :''', '''    : (!occasion && !general) ? "Tell us the occasion" : !f.payMethod ? "Choose how you will pay" :''')
sub('''      date:f.date || today, occasion: occasion || (general ? "Donation" : ""), item:{''', '''      date:f.date || today, occasion: occasion || (general ? "Donation" : ""), payMethod:f.payMethod, item:{''')
# the question
sub('''          {item && item.charge && <div className="sm:col-span-2 text-sm bg-orange-50 border border-orange-200 rounded-lg px-3 py-2 text-orange-800">Suggested donation: <b>£{item.charge}</b> — paid at the temple on the day.</div>}''',
'''          {item && item.charge && <div className="sm:col-span-2 text-sm bg-orange-50 border border-orange-200 rounded-lg px-3 py-2 text-orange-800">Suggested donation: <b>£{item.charge}</b></div>}
          {item && <div className="sm:col-span-2 space-y-2">
            <div className={lbl}>How will you pay? *</div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">{Object.keys(BOOK_PAY).map(k => <button key={k} type="button" onClick={()=>setF({...f,payMethod:k})}
              className={"rounded-lg border px-3 py-2 text-sm font-semibold text-left " + (f.payMethod === k ? "bg-orange-500 border-orange-500 text-white" : "bg-white border-slate-200 text-slate-700 hover:bg-orange-50")}>{BOOK_PAY[k]}</button>)}</div>
            {f.payMethod === "temple" && <div className="text-xs text-slate-500">Pay on the day at the temple, in cash or by card.</div>}
            {f.payMethod === "online" && <BankBox config={config} who={f.name.trim()}/>}
          </div>}''')
# review
sub('''            {general && f.orderGiftAid && <div className="text-emerald-700">🇬🇧 Gift Aid declared · {f.orderGaHouse}, {f.orderGaPostcode}</div>}
            <div>{f.name} · {f.phone} · {f.email}</div>''', '''            {general && f.orderGiftAid && <div className="text-emerald-700">🇬🇧 Gift Aid declared · {f.orderGaHouse}, {f.orderGaPostcode}</div>}
            <div>Payment: <b>{BOOK_PAY[f.payMethod]}</b></div>
            {f.payMethod === "online" && <BankBox config={config} who={f.name.trim()}/>}
            <div>{f.name} · {f.phone} · {f.email}</div>''')
# my bookings
sub('''                <div className="text-xs text-slate-500">{o.occasion}</div>
                {o.adminNote &&''', '''                <div className="text-xs text-slate-500">{o.occasion}{o.payMethod ? " · " + BOOK_PAY[o.payMethod] : ""}</div>
                {o.payMethod === "online" && o.status !== "declined" && o.status !== "cancelled" && orgBank(config) && <div className="text-xs text-sky-700 mt-0.5">🏦 {orgBank(config)} · reference: {o.name}</div>}
                {o.adminNote &&''')
# admin list + WhatsApp
sub('''              <div className="text-sm text-slate-600">{bookingDate(o.date)} · {o.occasion}</div>''',
    '''              <div className="text-sm text-slate-600">{bookingDate(o.date)} · {o.occasion}</div>
              {o.payMethod && <div className={"text-xs font-semibold " + (o.payMethod === "online" ? "text-sky-700" : "text-slate-600")}>{BOOK_PAY[o.payMethod]}</div>}''')
sub('''      + (o.item.charge ? " Suggested donation £" + o.item.charge + (orgBank(config) ? ", at the temple or online." : ", paid at the temple.") : "") + (o.adminNote ? " " + o.adminNote.trim().replace(/([^.!?])$/, "$1.") : "")
      + (orgBank(config) ? " To donate online: " + orgBank(config) + " (reference: " + o.name + ")." : "")''',
'''      + (o.item.charge ? " Suggested donation £" + o.item.charge + (o.payMethod === "temple" ? ", paid at the temple (cash or card)." : o.payMethod === "online" ? ", by bank transfer." : orgBank(config) ? ", at the temple or online." : ", paid at the temple.") : "") + (o.adminNote ? " " + o.adminNote.trim().replace(/([^.!?])$/, "$1.") : "")
      + (orgBank(config) && o.payMethod !== "temple" ? " Bank details: " + orgBank(config) + " (reference: " + o.name + ", " + bookingDate(o.date) + ")." : "")''')
open(p, "w").write(s); print("ok")

# ── Part 2: the admin marks an accepted booking Paid (at the temple, or once the online payment is seen) ──
# booking.paid = { method:"temple"|"online", amount, on, by }; the booking's sponsorship entry gets bookingPaid + amount.
# Paid at the temple is already in that day's Rota Report, so only online payments count as income here.
s = open(p).read()
sub('''    if (d.bookingId) return rows.push({ stream:"rota", kind:"booking", date, donor:(d.donor || "").trim(), contact:d.contact || "", item:"Pooja booking · " + ar.name, amount:0, source:"Pooja booking" });''',
'''    if (d.bookingId) return rows.push(d.bookingPaid === "online" && parseFloat(d.amount) > 0
      ? { ...onDay(date), kind:"service", date, donor:(d.donor || "").trim(), contact:d.contact || "", item:"Pooja booking · " + ar.name, amount:parseFloat(d.amount), source:"Pooja booking (paid online)", serviceId:ar.serviceId || "" }
      : { stream:"rota", kind:"booking", date, donor:(d.donor || "").trim(), contact:d.contact || "", item:"Pooja booking · " + ar.name, amount:0, source:"Pooja booking" });''')
sub('''{section==="bookings"    && <MDBookings     generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} config={config} showToast={showToast} sponsorships={sponsorships} upSponsorships={upSponsorships} sevas={sevas} donors={donors} upDonors={upDonors}/>}''',
    '''{section==="bookings"    && <MDBookings     generalOffers={generalOffers} upGeneralOffers={upGeneralOffers} config={config} showToast={showToast} sponsorships={sponsorships} upSponsorships={upSponsorships} sevas={sevas} donors={donors} upDonors={upDonors} userName={userName}/>}''')
sub('''function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast, sponsorships=[], upSponsorships, sevas=[], donors, upDonors }) {''',
'''function MDBookings({ generalOffers=[], upGeneralOffers, config={}, showToast, sponsorships=[], upSponsorships, sevas=[], donors, upDonors, userName="" }) {
  const [payFor, setPayFor] = useState(null);     // { id, method, amount }
  const markPaid = (o, pay) => {
    const paid = pay ? { method: pay.method, amount: (parseFloat(pay.amount) || 0).toFixed(2), on: localDay(new Date()), by: userName } : null;
    if (pay && pay.method === "online" && !(parseFloat(pay.amount) > 0)) return showToast("Enter the amount received", "error");
    upGeneralOffers((generalOffers||[]).map(x => x.id === o.id ? (paid ? { ...x, paid } : (({ paid: _p, ...rest }) => rest)(x)) : x));
    if (upSponsorships) upSponsorships(sponsorships.map(a => ({ ...a, donations: (a.donations || []).map(d => d.bookingId !== o.id ? d
      : paid ? { ...d, bookingPaid: paid.method, amount: paid.amount, pay: paid.method === "online" ? "online" : "cash", payStatus: "received", receivedOn: paid.on, receivedBy: paid.by }
      : (({ bookingPaid: _b, ...rest }) => ({ ...rest, amount: "0.00" }))(d)) })));
    setPayFor(null);
    showToast(!paid ? "Back to not paid" : paid.method === "online" ? "Paid online — £" + paid.amount + " counted as income" : "Paid at the temple — counted in that day's Rota Report");
  };''')
sub('''              {o.payMethod && <div className={"text-xs font-semibold " + (o.payMethod === "online" ? "text-sky-700" : "text-slate-600")}>{BOOK_PAY[o.payMethod]}</div>}
            </div>''', '''              {o.payMethod && <div className={"text-xs font-semibold " + (o.payMethod === "online" ? "text-sky-700" : "text-slate-600")}>{BOOK_PAY[o.payMethod]}</div>}
            </div>
            {o.status === "accepted" && (o.paid
              ? <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700" title={(o.paid.on ? shortDay(o.paid.on) : "") + (o.paid.by ? " · " + o.paid.by : "")}>✅ Paid {o.paid.method === "online" ? "online £" + o.paid.amount : "at temple"}</span>
              : <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">⏳ Not paid yet</span>)}''')
sub('''              {(o.status === "accepted" || o.status === "declined") && (
                <a href=''', '''              {o.status === "accepted" && !o.paid && !(payFor && payFor.id === o.id) && <button onClick={()=>setPayFor({ id:o.id, method:o.payMethod || "temple", amount:o.item.charge || "" })}
                className="text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-lg font-bold">✓ Mark paid</button>}
              {o.status === "accepted" && o.paid && <button onClick={()=>markPaid(o, null)} className="text-xs text-slate-500 underline">Undo paid</button>}
              {(o.status === "accepted" || o.status === "declined") && (
                <a href=''')
sub('''          {noteFor && noteFor.id === o.id ? (''', '''          {payFor && payFor.id === o.id && (
            <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-2 space-y-2">
              <div className="flex rounded-md border border-emerald-300 overflow-hidden text-xs font-semibold">
                {[["temple","💵 At the temple (cash/card)"],["online","🌐 Online — seen in the bank"]].map(([k, l], i) => <button key={k} onClick={()=>setPayFor({ ...payFor, method:k })}
                  className={"flex-1 px-2 py-1.5 " + (i ? "border-l border-emerald-300 " : "") + (payFor.method === k ? "bg-emerald-600 text-white" : "bg-white text-slate-700")}>{l}</button>)}</div>
              {payFor.method === "online"
                ? <label className="flex items-center gap-2 text-xs text-slate-600">Amount received £<input type="number" min="0" step="0.01" value={payFor.amount} onChange={e=>setPayFor({ ...payFor, amount:e.target.value })} className="w-28 border border-slate-300 rounded-md px-2 py-1 text-sm"/></label>
                : <p className="text-[11px] text-slate-600">Money paid at the temple is entered on that day's Rota Report (donation book), so it is counted there — this just marks the booking paid.</p>}
              <div className="flex gap-2"><button onClick={()=>markPaid(o, payFor)} className="text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-lg font-bold">Save — paid</button>
                <button onClick={()=>setPayFor(null)} className="text-xs text-slate-500">Cancel</button></div>
            </div>)}
          {noteFor && noteFor.id === o.id ? (''')
sub('''            {l} {k !== "all" && <span className="opacity-75">({all.filter(o=>o.status===k).length})</span>}</button>''',
    '''            {l} {k !== "all" && <span className="opacity-75">({all.filter(o=>o.status===k).length}{k === "accepted" && all.some(o=>o.status==="accepted" && !o.paid) ? " · " + all.filter(o=>o.status==="accepted" && !o.paid).length + " unpaid" : ""})</span>}</button>''')
open(p, "w").write(s); print("ok part 2")
