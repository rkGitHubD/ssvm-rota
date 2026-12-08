# Sponsorships: Gift Aid (as on Rota Report donations), Paid by (cash / card / online) and a money status:
# Promised until an admin marks it Received (later: only the treasurer / bank authority, see canConfirmMoney).
# Only received sponsorships count as income (revenue streams, budgets) and in the Gift Aid report.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)

# ── helpers
sub('''function SponsorshipForm({ initial, items, sevas, budgets = [], donors = [], onSave, onCancel, showToast }) {''',
'''// Sponsorship money: "promised" until someone confirms it arrived (bank or cash in hand); older records count as received
const spReceived = d => (d.payStatus || "received") === "received";
// Who may mark sponsorship money as received: any admin for now (later only the treasurer / bank authority)
const canConfirmMoney = role => role === "admin";
const todayYmd = () => localDay(new Date());
function SponsorPayment({ f, setF, canConfirm, userName, org }) {
  const rec = spReceived(f) && !!f.payStatus, legacy = !f.payStatus && !!f.id;
  const mark = on => setF({ ...f, payStatus: on ? "received" : "promised", receivedOn: on ? todayYmd() : "", receivedBy: on ? (userName || "") : "" });
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-3">
      <div className="text-xs font-extrabold uppercase tracking-wider text-slate-600">3 · Payment and Gift Aid</div>
      <div>
        <div className="text-xs font-semibold text-slate-600 mb-1">Paid by *</div>
        <div className="flex gap-2">{Object.keys(PAY_LABEL).map(k => <button key={k} type="button" onClick={()=>setF({ ...f, pay: k })}
          className={"flex-1 py-2 rounded-lg text-sm font-semibold border " + (f.pay === k ? "bg-indigo-600 text-white border-indigo-600" : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50")}>{PAY_LABEL[k]}</button>)}</div>
      </div>
      <div className={"rounded-lg border p-2.5 flex items-center gap-2 flex-wrap " + (rec || legacy ? "bg-emerald-50 border-emerald-200" : "bg-amber-50 border-amber-200")}>
        <span className="flex-1 min-w-[10rem] text-sm">{rec ? <><b className="text-emerald-700">✅ Received</b><span className="text-xs text-slate-600"> · {f.receivedOn ? shortDay(f.receivedOn) : ""}{f.receivedBy ? " · by " + f.receivedBy : ""}</span></>
          : legacy ? <><b className="text-emerald-700">✅ Received</b><span className="text-xs text-slate-600"> · recorded before payment status</span></>
          : <><b className="text-amber-700">⏳ Promised</b><span className="text-xs text-slate-600"> · until the money is in the bank or cash in hand</span></>}</span>
        {canConfirm ? (rec || legacy
            ? <button type="button" onClick={()=>mark(false)} className="text-xs text-slate-500 underline">Back to Promised</button>
            : <button type="button" onClick={()=>mark(true)} className="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold px-3 py-1.5 rounded-lg">Mark as received</button>)
          : !rec && !legacy && <span className="text-[11px] text-slate-500">The treasurer marks it received.</span>}
      </div>
      <GiftAidFields on={!!f.giftAid} house={f.gaHouse} postcode={f.gaPostcode} amount={f.amount} org={org}
        onChange={(k, v) => setF({ ...f, [{ orderGiftAid: "giftAid", orderGaHouse: "gaHouse", orderGaPostcode: "gaPostcode" }[k]]: v })}/>
    </div>
  );
}
function SponsorshipForm({ initial, items, sevas, budgets = [], donors = [], onSave, onCancel, showToast, canConfirm = false, userName = "", org = "" }) {''')

# ── form: save checks, donor pick fills Gift Aid, section 3
sub('''    if (!dates.length) return showToast(f.frequency === "one-off" ? "Add at least one date" : "Choose a start date","error");
    const amt = parseFloat(f.amount).toFixed(2);''', '''    if (!dates.length) return showToast(f.frequency === "one-off" ? "Add at least one date" : "Choose a start date","error");
    if (!f.pay && !(f.id && !f.payStatus)) return showToast("Choose how it is paid: cash, card or online","error");
    if (f.giftAid && (!(f.gaHouse || "").trim() || !UK_POSTCODE.test((f.gaPostcode || "").trim()))) return showToast("Gift Aid needs the house name or number and a UK postcode","error");
    const amt = parseFloat(f.amount).toFixed(2);''')
sub('''    onSave({ ...rest, family: cleanFamily(f.family), amount: amt, rotaDates: dates,''',
'''    onSave({ ...rest, payStatus: rest.payStatus || (rest.id ? "received" : "promised"), giftAid: !!f.giftAid, gaHouse: f.giftAid ? (f.gaHouse || "").trim() : "", gaPostcode: f.giftAid ? (f.gaPostcode || "").trim().toUpperCase() : "",
      family: cleanFamily(f.family), amount: amt, rotaDates: dates,''')
sub('''      <label className={lbl}>Amount paid £ *<input type="number" min="0" step="0.01" value={f.amount}''',
    '''      <label className={lbl}>Amount £ *<input type="number" min="0" step="0.01" value={f.amount}''')
sub('''              family: cleanFamily(f.family).length ? f.family : (d.family || []) } : { ...f, donor:v }); }}''',
'''              family: cleanFamily(f.family).length ? f.family : (d.family || []),
              ...(!f.giftAid && d.giftAid ? { giftAid: true, gaHouse: d.gaHouse || "", gaPostcode: d.gaPostcode || "" } : {}) } : { ...f, donor:v }); }}''')
sub('''      <label className={lbl+" sm:col-span-2"}>Notes<input value={f.notes||""} onChange={e=>setF({...f,notes:e.target.value})} placeholder="Optional" className={ic}/></label>
      </div>
      <div className="flex gap-2 flex-wrap">''', '''      <label className={lbl+" sm:col-span-2"}>Notes<input value={f.notes||""} onChange={e=>setF({...f,notes:e.target.value})} placeholder="Optional" className={ic}/></label>
      </div>
      <SponsorPayment f={f} setF={setF} canConfirm={canConfirm} userName={userName} org={org}/>
      <div className="flex gap-2 flex-wrap">''')

# ── screen: props, donor Gift Aid kept, list column, quick "received", filter
sub('''function MDSponsorships({ sponsorships=[], upSponsorships, showToast, sevas=[], budgets=[], upBudgets=null, config={}, donors=[], upDonors=()=>{} }) {''',
    '''function MDSponsorships({ sponsorships=[], upSponsorships, showToast, sevas=[], budgets=[], upBudgets=null, config={}, donors=[], upDonors=()=>{}, userRole="", userName="" }) {
  const canConfirm = canConfirmMoney(userRole);
  const [payFilter, setPayFilter] = useState("");''')
sub('''sponsorships.forEach(a => (a.donations || []).forEach(d => { const k = donorKey(d.donor); if (k && !m[k]) m[k] = { name: d.donor.trim(), contact: d.contact, email: d.email, gothram: d.gothram, nakshatram: d.nakshatram }; }));''',
    '''sponsorships.forEach(a => (a.donations || []).forEach(d => { const k = donorKey(d.donor); if (k && !m[k]) m[k] = { name: d.donor.trim(), contact: d.contact, email: d.email, gothram: d.gothram, nakshatram: d.nakshatram, giftAid: d.giftAid, gaHouse: d.gaHouse, gaPostcode: d.gaPostcode }; }));''')
sub('''  const shown = records.filter(r => (!itemFilter || r.areaId === itemFilter) && (!statusFilter || r.status === statusFilter)''',
    '''  const shown = records.filter(r => (!itemFilter || r.areaId === itemFilter) && (!statusFilter || r.status === statusFilter)
    && (!payFilter || (payFilter === "promised" ? !spReceived(r) : spReceived(r)))''')
sub('''      nakshatram: (rec.nakshatram||"").trim(), family: cleanFamily(rec.family) }).filter(''',
    '''      nakshatram: (rec.nakshatram||"").trim(), family: cleanFamily(rec.family), ...(rec.giftAid ? { giftAid: true, gaHouse: rec.gaHouse, gaPostcode: rec.gaPostcode } : {}) }).filter(''')
sub('''  const remove = r => { upSponsorships(''', '''  const markReceived = r => { upSponsorships(items.map(a => a.id === r.areaId ? { ...a, donations:(a.donations||[]).map(d => d.id === r.id ? { ...d, payStatus:"received", receivedOn: todayYmd(), receivedBy: userName } : d) } : a));
    showToast("£" + parseFloat(r.amount || 0).toFixed(2) + " from " + r.donor + " marked received"); };
  const promised = records.filter(r => !spReceived(r)), promisedAmt = promised.reduce((t, r) => t + parseFloat(r.amount || 0), 0);
  const remove = r => { upSponsorships(''')
sub('''onSave={saveRecord} onCancel={()=>setForm(null)} showToast={showToast}/>}''',
    '''onSave={saveRecord} onCancel={()=>setForm(null)} showToast={showToast} canConfirm={canConfirm} userName={userName} org={config.fullName || config.orgName}/>}''')
sub('''  const blank = { donor:"", contact:"", email:"", gothram:"", nakshatram:"", family:[], itemKey:"",''',
    '''  const blank = { donor:"", contact:"", email:"", pay:"", payStatus:"promised", giftAid:false, gaHouse:"", gaPostcode:"", gothram:"", nakshatram:"", family:[], itemKey:"",''')
sub('''records.filter(r => r.status === "Completed").length + " completed"}>''',
    '''records.filter(r => r.status === "Completed").length + " completed" + (promised.length ? " · ⏳ " + promised.length + " promised (" + gbp0(promisedAmt) + ")" : "")}>''')
sub('''{["Upcoming","Active","Completed"].map(x => <option key={x}>{x}</option>)}</select>''',
    '''{["Upcoming","Active","Completed"].map(x => <option key={x}>{x}</option>)}</select>
          <select value={payFilter} onChange={e=>setPayFilter(e.target.value)} className={ic}><option value="">Promised or received</option><option value="promised">⏳ Promised</option><option value="received">✅ Received</option></select>''')
sub('''<th className={th+" text-right"}>Paid</th><th className={th}>How often</th>''', '''<th className={th+" text-right"}>Amount</th><th className={th}>Payment</th><th className={th}>How often</th>''')
sub('''                    <td className="px-2 py-2 text-right font-semibold">{gbp0(parseFloat(r.amount||0))}</td>
                    <td className="px-2 py-2 capitalize">{r.frequency}</td>''', '''                    <td className="px-2 py-2 text-right font-semibold">{gbp0(parseFloat(r.amount||0))}</td>
                    <td className="px-2 py-2 whitespace-nowrap">
                      {spReceived(r) ? <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700" title={r.receivedOn ? "Received " + shortDay(r.receivedOn) + (r.receivedBy ? " by " + r.receivedBy : "") : ""}>✅ Received</span>
                        : <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">⏳ Promised</span>}
                      {r.pay && <span className="text-xs text-slate-500 ml-1">{(PAY_LABEL[r.pay] || "").split(" ").slice(1).join(" ")}</span>}
                      {r.giftAid && <span className="text-xs text-emerald-700 font-semibold ml-1" title="Gift Aid declared">· GA</span>}
                      {!spReceived(r) && canConfirm && <button onClick={()=>markReceived(r)} className="block mt-1 text-[11px] bg-emerald-600 text-white px-2 py-0.5 rounded font-bold">Mark received</button>}
                    </td>
                    <td className="px-2 py-2 capitalize">{r.frequency}</td>''')
sub('''            <table className="w-full text-sm min-w-[900px]">''', '''            <table className="w-full text-sm min-w-[1000px]">''')

# ── pass the user down
sub('''{section==="sponsorships" && <MDSponsorships sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast} sevas={sevas} budgets={budgets} upBudgets={upBudgets} config={config} donors={donors} upDonors={upDonors}/>}''',
    '''{section==="sponsorships" && <MDSponsorships sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast} sevas={sevas} budgets={budgets} upBudgets={upBudgets} config={config} donors={donors} upDonors={upDonors} userRole={userRole} userName={userName}/>}''')
sub('''poster={}, upPoster, standingOrders=[], upStandingOrders }) {''', '''poster={}, upPoster, standingOrders=[], upStandingOrders, userRole="", userName="" }) {''')
sub('''poster={poster} upPoster={upPoster} standingOrders={standingOrders} upStandingOrders={upStandingOrders}/>}''',
    '''poster={poster} upPoster={upPoster} standingOrders={standingOrders} upStandingOrders={upStandingOrders} userRole={userRole} userName={(currentUser && currentUser.name) || ""}/>}''')

# ── money: only received sponsorships are income; their Gift Aid is income too
sub('''    rows.push({ stream:"sponsor", kind:"sponsor", date, donor:(d.donor || "").trim(), contact:d.contact || "", item:ar.name + (dates.length > 1 ? " · " + dates.length + " days" : ""),
      amount:parseFloat(d.amount) || 0, source:"Sponsorship", budgetLinks:d.budgetLinks || [], areaId:ar.id }); }));''',
'''    const amt = parseFloat(d.amount) || 0;
    if (!spReceived(d)) return rows.push({ stream:"sponsor", kind:"promised", promised:true, date, donor:(d.donor || "").trim(), item:ar.name, amount:amt, source:"Sponsorship (promised)", budgetLinks:d.budgetLinks || [], areaId:ar.id });
    rows.push({ stream:"sponsor", kind:"sponsor", date, donor:(d.donor || "").trim(), contact:d.contact || "", item:ar.name + (dates.length > 1 ? " · " + dates.length + " days" : ""),
      amount:amt, source:"Sponsorship", budgetLinks:d.budgetLinks || [], areaId:ar.id });
    if (d.giftAid && amt) rows.push({ stream:"giftaid", kind:"giftaid", date, donor:"", item:"Gift Aid claim · " + (d.donor || "").trim(), amount:Math.round(amt * 25) / 100, source:"Gift Aid (HMRC)" }); }));''')
sub('''    if (!r.amount) return;
    const row = { donor:r.donor || "—",''', '''    if (!r.amount) return;
    if (r.promised) { const y = String(r.date).slice(0, 4), b = (r.budgetLinks || []).map(l => budgets.find(x => x.id === l.budgetId)).find(Boolean)
        || budgets.filter(x => String(x.year) === y).find(x => (x.lines || []).some(l => { const it = lineItemOf(sponsorships, l); return it && it.id === r.areaId; }));
      if (b) { const f = by[b.id] = by[b.id] || { total:0, rows:[], lines:{} }; f.promised = (f.promised || 0) + r.amount; }
      return; }
    const row = { donor:r.donor || "—",''')
# revenue streams: promised money shown on the sponsorship tile, not in the totals
sub('''  const inYear = rows.filter(r => r.date.slice(0, 4) === String(year) && r.amount > 0);''',
    '''  const inYear = rows.filter(r => r.date.slice(0, 4) === String(year) && r.amount > 0 && !r.promised);
  const promisedIn = rows.filter(r => r.date.slice(0, 4) === String(year) && r.promised).reduce((t, r) => t + r.amount, 0);''')
sub('''              <div className="text-[10px] text-slate-400">From: {s.where}</div>''',
    '''              {s.key === "sponsor" && promisedIn > 0 && <div className="text-[11px] font-semibold text-amber-700">+ {gbp0(promisedIn)} promised</div>}
              <div className="text-[10px] text-slate-400">From: {s.where}</div>''')

# Gift Aid report: received sponsorships with a declaration
sub('''function GiftAidPanel({ sheets, bookings=[] }) {''', '''function GiftAidPanel({ sheets, bookings=[], sponsorships=[], inMonth=()=>true }) {''')
sub('''      .map(o => ({ name:o.name, gaHouse:o.gaHouse, gaPostcode:o.gaPostcode, amount:o.amount, sheetDate:o.date, source:"Book Pooja", booking:true })))''',
    '''      .map(o => ({ name:o.name, gaHouse:o.gaHouse, gaPostcode:o.gaPostcode, amount:o.amount, sheetDate:o.date, source:"Book Pooja", booking:true })))
    .concat(sponsorships.flatMap(a => (a.donations || []).filter(d => d.giftAid && spReceived(d) && parseFloat(d.amount) > 0)
      .map(d => ({ name:d.donor, gaHouse:d.gaHouse, gaPostcode:d.gaPostcode, amount:d.amount, sheetDate:d.receivedOn || ((d.rotaDates || []).slice().sort()[0]) || d.startDate || "", source:"Sponsorship · " + a.name })))
      .filter(d => inMonth(d.sheetDate)))''')
sub('''      <GiftAidPanel sheets={sorted} bookings=''', '''      <GiftAidPanel sheets={sorted} sponsorships={sponsorships} inMonth={function(d){ return filterMonth==="all" || String(d||"").slice(0,7)===filterMonth; }} bookings=''')
open(p, "w").write(s)
print("ok")
