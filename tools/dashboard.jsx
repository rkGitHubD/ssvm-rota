// ─── Admin Dashboard ─────────────────────────────────────────────────────────
// Next rota, things needing action, finance, rota & people, temple, and the
// unfilled weeks of the next 3 months. Tiles open the screen they come from
// (Master Data sections through MD_START).
const MD_START = { section: null };
const ymdOf = d => { const x = d instanceof Date ? d : new Date(d); return isNaN(x) ? "" : x.getFullYear() + "-" + String(x.getMonth()+1).padStart(2,"0") + "-" + String(x.getDate()).padStart(2,"0"); };
const nOf = (n, one, many) => n + " " + (n === 1 ? one : many);
const gbp0 = n => (n < 0 ? "−£" : "£") + Math.abs(Math.round(n || 0)).toLocaleString("en-GB");

function DashSection({ title, right, children }) {
  return (
    <section className="space-y-2.5">
      <div className="flex items-center justify-between gap-2 px-1">
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">{title}</h3>
        {right}
      </div>
      {children}
    </section>
  );
}

// One figure. tone colours the value; bar = 0..1 progress
function Kpi({ label, value, sub, tone="slate", bar, onClick }) {
  const TONE = { slate:"text-slate-900", green:"text-emerald-700", red:"text-red-600", amber:"text-amber-700", indigo:"text-indigo-700" };
  const BAR  = { slate:"bg-slate-400", green:"bg-emerald-500", red:"bg-red-500", amber:"bg-amber-500", indigo:"bg-indigo-500" };
  return (
    <button onClick={onClick} disabled={!onClick}
      className="bg-white rounded-2xl border border-slate-200 shadow-sm p-3.5 md:p-4 text-left w-full h-full min-w-0 flex flex-col justify-start enabled:hover:border-indigo-300 enabled:hover:shadow transition">
      <div className="text-[11px] md:text-xs font-semibold text-slate-500 truncate">{label}</div>
      <div className={"text-xl md:text-2xl font-extrabold tabular-nums leading-tight mt-1 truncate " + TONE[tone]}>{value}</div>
      {bar != null && (
        <div className="h-1.5 bg-slate-100 rounded-full mt-2 overflow-hidden">
          <div className={"h-full rounded-full " + BAR[tone]} style={{ width: Math.max(0, Math.min(100, bar * 100)) + "%" }}/>
        </div>
      )}
      {sub && <div className="text-[11px] md:text-xs text-slate-500 mt-1.5 leading-snug">{sub}</div>}
    </button>
  );
}

function Dashboard({ allSlots, rotas, members, activities, config, setTab, sponsorships=[], prasadham=[], priests=[], rotaSheets=[],
                     generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[] }) {
  const today = new Date(); today.setHours(0,0,0,0);
  const todayStr = ymdOf(today);
  const [finPeriod, setFinPeriod] = useState("month");
  const getName = id => members.find(m=>m.id===id)?.name||"—";
  const openMD = section => { MD_START.section = section; setTab("Master Data"); };

  // ── Rota window: today to 3 months ahead ──
  const horizon = new Date(today); horizon.setMonth(horizon.getMonth() + 3);
  const isClosed = s => !!closedOn(itineraries, ymdOf(s.date));   // temple closed that day: not counted
  const upcoming = allSlots.filter(s => { const d = new Date(s.date); return d >= today && d <= horizon && !isClosed(s); });
  const covered  = r => !!(r && (r.lead || r.committee));
  // A slot is confirmed when Committee-led, or Lead and Secondary are both set and confirmed
  const confirmed = r => !!(r && (r.committee || (r.lead && r.leadConfirmed !== false
                       && (r.secondary||[]).length && r.secondaryConfirmed !== false)));
  // One entry per date: a special on a Sunday is the same day as the Sunday
  const byDay = slots => Object.values(slots.reduce((m, s) => { const d = ymdOf(s.date);
    (m[d] = m[d] || { day:d, date:s.date, slots:[] }).slots.push(s); return m; }, {}))
    .sort((a, b) => a.day < b.day ? -1 : 1);
  const dayCovered   = g => g.slots.some(s => covered(rotas[s.key]));
  const dayConfirmed = g => g.slots.some(s => confirmed(rotas[s.key]));
  const upDays   = byDay(upcoming);
  const unfilled = upDays.filter(g => !dayCovered(g));
  const tbc      = upDays.filter(g => dayCovered(g) && !dayConfirmed(g));   // has a lead, not confirmed yet
  const toConfirm = unfilled.length + tbc.length;

  // ── Rota year coverage (days, closed days left out) ──
  const yearDays    = byDay(allSlots.filter(s => new Date(s.date).getFullYear() === config.year && !isClosed(s)));
  const yearSlots   = yearDays;
  const yearCovered = yearDays.filter(dayCovered).length;
  const yearMissing = yearDays.filter(g => !dayCovered(g));
  const yearMissingAhead = yearMissing.filter(g => g.day >= todayStr).length;

  // ── Needs attention ──
  const pendingReq = Object.values(rotas).reduce((t,r) =>
      t + (r.slotRequests||[]).filter(x=>x.status==="pending").length
        + Object.values(r.actInterest||{}).filter(x=>x && x.status==="pending").length, 0)
    + generalOffers.filter(x => x.status==="pending" && !isSwap(x) && !isBooking(x)).length;
  const pendingSwaps    = generalOffers.filter(x => isSwap(x) && x.status==="pending").length;
  const pendingBookings = generalOffers.filter(x => isBooking(x) && x.status==="pending").length;
  const pendingMembers  = members.filter(m => m.approved===false).length;
  const openSheets      = rotaSheets.filter(s => s.status !== "closed" && ymdOf(s.date) && ymdOf(s.date) < todayStr).length;
  const next8 = byDay(allSlots.filter(s => new Date(s.date) >= today && !isClosed(s))).slice(0, 8);   // rota days
  const hasPrasadham = g => g.slots.some(s => (rotas[s.key]||{}).prasadhamId);
  const noPrasadham = prasadham.length ? next8.filter(g => !hasPrasadham(g)).length : 0;
  // Rota days (one per date) in the next 3 months with no sponsor booked or service paid
  const sponsoredDays = new Set(sponsorships.flatMap(a => (a.donations||[]).flatMap(d => [...(d.rotaDates||[]), ...sponsorDates(d)])));
  const upcomingDays = upDays.map(g => g.day);
  const unsponsored = upcomingDays.filter(day => !sponsoredDays.has(day) && servicePaidOn(rotaSheets, day).length === 0).length;
  // Next special occasion or dated pooja/event (not a closure), from today
  const nextOccasion = (() => {
    const c = [];
    allSlots.forEach(s => { if (s.isSpecial && ymdOf(s.date) >= todayStr && !isClosed(s)) c.push({ day: ymdOf(s.date), name: s.label || s.tag || "Special occasion" }); });
    itineraries.forEach(it => { if (it.published && it.date && !isClosure(it) && it.date >= todayStr) c.push({ day: it.date, name: it.title || "Pooja", time: it.time }); });
    c.sort((a, b) => a.day < b.day ? -1 : 1);
    if (!c.length) return null;
    const names = [...new Set(c.filter(x => x.day === c[0].day).map(x => x.name))];
    const days = Math.round((new Date(c[0].day + "T12:00:00") - new Date(todayStr + "T12:00:00")) / 86400000);
    return { day: c[0].day, names, days, time: c[0].time };
  })();
  const attention = [
    { n:pendingReq,      icon:"📥", one:"volunteer request",            many:"volunteer requests",            go:()=>setTab("Requests") },
    { n:pendingMembers,  icon:"👤", one:"new member awaiting approval", many:"new members awaiting approval", go:()=>openMD("members") },
    { n:pendingSwaps,    icon:"🔁", one:"swap request",                 many:"swap requests",                 go:()=>openMD("assignments") },
    { n:pendingBookings, icon:"🪔", one:"Pooja booking to answer",      many:"Pooja bookings to answer",      go:()=>openMD("bookings") },
    { n:toConfirm,       icon:"⏳", one:"week of Rota isn't confirmed yet", many:"weeks of Rota aren't confirmed yet", go:()=>setTab("Rota Calendar") },
    { n:openSheets,      icon:"📋", one:"past Rota Sheet not closed",   many:"past Rota Sheets not closed",   go:()=>setTab("Rota Sheet") },
    { n:unsponsored,     icon:"🤝", one:"rota week without a sponsor", many:"rota weeks without a sponsor", go:()=>openMD("sponsorships") },
    { n:noPrasadham,     icon:"🍛", one:"out of " + next8.length + " weeks without Prasadham confirmation", many:"out of " + next8.length + " weeks without Prasadham confirmation", go:()=>openMD("prasadham") },
  ].filter(a => a.n > 0);

  // ── Finance (closed Rota Sheets + hundi counts) ──
  const inPeriod = d => { const s = ymdOf(d); return finPeriod === "month" ? s.slice(0,7) === todayStr.slice(0,7) : s.slice(0,4) === todayStr.slice(0,4); };
  const amt = (o, f="amount") => parseFloat((o||{})[f] || 0) || 0;
  const closed  = rotaSheets.filter(s => s.status === "closed" && inPeriod(s.date));
  const archana = closed.reduce((t,s) => t + amt(s.archanaTickets), 0);
  const donate  = closed.reduce((t,s) => t + amt(s.donationBook), 0);
  const hundiIn = closed.reduce((t,s) => t + amt(s.hundi), 0) + hundi.filter(h => inPeriod(h.date + "T12:00:00")).reduce((t,h) => t + amt(h), 0);
  const income  = archana + donate + hundiIn;
  const expense = closed.reduce((t,s) => t + amt(s.expenseVouchers), 0);
  const cash    = DENOMS.reduce((t,d) => t + parseFloat((cashInHand||{})[d.label] || 0) * d.val, 0);
  const periodName = finPeriod === "month" ? today.toLocaleDateString("en-GB",{month:"long"}) : String(today.getFullYear());

  // ── Temple ──
  const yr = today.getFullYear();
  const spons = sponsorships.flatMap(a => (a.donations||[]).map(d => ({ d, st:sponsorStatus(sponsorDates(d)) })));
  const activeSp = spons.filter(x => x.st.status === "Active" || x.st.status === "Upcoming");
  const activeSpAmt = activeSp.reduce((t,x) => t + amt(x.d), 0);
  const yrBudgets = budgets.filter(b => b.year === yr);
  const funding = budgetFunding(sponsorships);
  const budgetCostT = yrBudgets.reduce((t,b) => t + budgetCost(b), 0);
  const budgetGot   = yrBudgets.reduce((t,b) => t + ((funding[b.id]||{}).total || 0), 0);
  const bookingsMonth = generalOffers.filter(o => isBooking(o) && o.status === "accepted" && String(o.date||"").slice(0,7) === todayStr.slice(0,7));
  const nextPrasadham = prasadham.length ? next8.filter(hasPrasadham).length : 0;

  // ── People ──
  const active = members.filter(m => m.approved !== false && m.approved !== "rejected");
  const nLead = active.filter(m=>m.role==="primary").length, nSec = active.filter(m=>m.role==="secondary").length, nVol = active.filter(m=>m.role==="volunteer").length;
  const sheetsYear = rotaSheets.filter(s => ymdOf(s.date).slice(0,4) === String(yr));
  // Every finished rota day of the rota year should have a closed Rota Sheet
  const doneDays = yearDays.filter(g => g.day < todayStr);
  // How the year's total is made up: Sundays + other (special) days − closed days
  const yearAll    = byDay(allSlots.filter(s => new Date(s.date).getFullYear() === config.year));
  const isSundayG  = g => new Date(g.day + "T12:00:00").getDay() === 0;
  const ySundays   = yearAll.filter(isSundayG).length;
  const yOther     = yearAll.filter(g => !isSundayG(g));
  const yClosed    = yearAll.filter(g => closedOn(itineraries, g.day)).length;
  const dayName    = g => new Date(g.day + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short" })
                        + " " + g.slots.map(s => s.label || s.tag || "Special").join(" & ");
  const closedSheetDays = new Set(rotaSheets.filter(s => s.status === "closed").map(s => ymdOf(s.date)));
  const sheetsDone = doneDays.filter(g => closedSheetDays.has(g.day)).length;

  return (
    <div className="space-y-6 max-w-5xl">
/*NEXT_ROTA*/

      {/* ── Needs attention ── */}
      <DashSection title="Needs attention · next 3 months">
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm divide-y divide-slate-100 overflow-hidden">
          {nextOccasion && (
            <button onClick={()=>setTab("Rota Calendar")} className="w-full px-4 py-3 flex items-center gap-3 text-left bg-violet-50 hover:bg-violet-100">
              <span className="text-lg w-6 text-center flex-shrink-0">🪔</span>
              <span className="flex-1 min-w-0 text-sm text-slate-700">
                {nextOccasion.days > 1
                  ? <><b className="text-violet-800 tabular-nums">{nextOccasion.days} days</b> to our next special pooja </>
                  : <>Our next special pooja is <b className="text-violet-800">{nextOccasion.days === 0 ? "today" : "tomorrow"}</b>: </>}
                <b className="text-slate-900">“{nextOccasion.names.join(" & ")}”</b>
                <span className="text-slate-500"> · {new Date(nextOccasion.day + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short" })}{nextOccasion.time ? " " + nextOccasion.time : ""}</span>
              </span>
              <span className="text-slate-300 text-lg flex-shrink-0">›</span>
            </button>
          )}
          {attention.length === 0 && (
            <div className="px-4 py-3.5 flex items-center gap-3 text-sm text-emerald-700 font-semibold"><span className="text-lg">✅</span>Nothing waiting — all clear</div>
          )}
          {attention.map((a, i) => (
            <button key={i} onClick={a.go} className="w-full px-4 py-3 flex items-center gap-3 text-left hover:bg-slate-50">
              <span className="text-lg w-6 text-center flex-shrink-0">{a.icon}</span>
              <span className="flex-1 min-w-0 text-sm text-slate-700"><b className="text-slate-900 tabular-nums">{a.n}</b> {a.n === 1 ? a.one : a.many}</span>
              <span className="text-slate-300 text-lg flex-shrink-0">›</span>
            </button>
          ))}
        </div>
      </DashSection>

      {/* ── Finance ── */}
      <DashSection title={"Finance · " + periodName} right={
        <div className="flex bg-slate-100 rounded-lg p-0.5 gap-0.5">
          {[["month","Month"],["year","Year"]].map(([k,l]) => (
            <button key={k} onClick={()=>setFinPeriod(k)} className={"px-3 py-1 rounded-md text-xs font-semibold " + (finPeriod===k ? "bg-white text-indigo-700 shadow-sm" : "text-slate-500")}>{l}</button>
          ))}
        </div>}>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5 md:gap-3">
          <Kpi label="Income" value={gbp0(income)} tone="green" onClick={()=>openMD("finance")}
            sub={"Archana " + gbp0(archana) + " · Donations " + gbp0(donate) + " · Hundi " + gbp0(hundiIn)}/>
          <Kpi label="Expenses" value={gbp0(expense)} tone={expense ? "red" : "slate"} onClick={()=>openMD("finance")}
            sub={closed.length + " closed sheet" + (closed.length===1?"":"s")}/>
          <Kpi label="Net" value={gbp0(income - expense)} tone={income - expense < 0 ? "red" : "indigo"} onClick={()=>openMD("finance")}
            sub="Income less expenses"/>
          <Kpi label="Cash in hand" value={gbp0(cash)} onClick={()=>openMD("cash")} sub="From the last count"/>
        </div>
      </DashSection>

      {/* ── Rota & people ── */}
      <DashSection title={"Rota & people · " + config.year}>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5 md:gap-3">
          <Kpi label={"Rota days covered · " + config.year} value={doneDays.length + " / " + yearDays.length} tone="indigo"
            bar={yearDays.length ? doneDays.length / yearDays.length : 0} onClick={()=>setTab("Rota Calendar")}
            sub={<>
              <span className="block">{ySundays} Sundays + {yOther.length} other day{yOther.length === 1 ? "" : "s"} − {yClosed} closed</span>
              <span className="block">{(yearDays.length - doneDays.length) + " still to come" + (yearMissingAhead ? " · " + yearMissingAhead + " without a Rota Lead" : "")}</span>
              {yOther.length > 0 && <span className="block mt-1 text-[10px] leading-snug text-slate-400">Other days: {yOther.map(dayName).join(" · ")}</span>}
            </>}/>
          <Kpi label={"Rota Sheets closed · " + config.year} value={sheetsDone + " / " + doneDays.length} onClick={()=>setTab("Rota Sheet")}
            tone={sheetsDone === doneDays.length ? "green" : "amber"} bar={doneDays.length ? sheetsDone / doneDays.length : 0}
            sub={sheetsDone + " out of " + doneDays.length + " finished rota days" + (openSheets ? " · " + openSheets + " still open" : "")}/>
          <Kpi label="Rota confirmation · next 3 months" value={(upDays.length - toConfirm) + " / " + upDays.length}
            tone={toConfirm ? "amber" : "green"} bar={upDays.length ? (upDays.length - toConfirm) / upDays.length : 0}
            onClick={()=>setTab("Rota Calendar")} sub={tbc.length + " awaiting confirmation · " + unfilled.length + " unfilled"}/>
          <Kpi label="Members" value={active.length} onClick={()=>openMD("members")}
            sub={nOf(nLead,"lead","leads") + " · " + nSec + " secondary · " + nOf(nVol,"volunteer","volunteers")}/>
        </div>
      </DashSection>

      {/* ── Temple ── */}
      <DashSection title="Temple">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5 md:gap-3">
          <Kpi label="Sponsorships" value={activeSp.length} onClick={()=>openMD("sponsorships")}
            sub={"active or upcoming · " + gbp0(activeSpAmt)}/>
          <Kpi label={"Budgets " + yr} value={budgetCostT ? Math.round(budgetGot / budgetCostT * 100) + "%" : "—"}
            tone={budgetCostT && budgetGot >= budgetCostT ? "green" : "amber"} bar={budgetCostT ? Math.max(budgetGot / budgetCostT, 0.02) : null}
            onClick={()=>openMD("finance")} sub={budgetCostT ? gbp0(budgetGot) + " of " + gbp0(budgetCostT) + " funded" : "No budgets set"}/>
          <Kpi label="Pooja bookings" value={bookingsMonth.length} onClick={()=>openMD("bookings")}
            sub={"accepted for " + today.toLocaleDateString("en-GB",{month:"long"}) + (pendingBookings ? " · " + pendingBookings + " waiting" : "")}/>
          <Kpi label="Prasadham planned" value={nextPrasadham + " / " + next8.length} tone={nextPrasadham === next8.length ? "green" : "amber"}
            bar={next8.length ? nextPrasadham / next8.length : 0} onClick={()=>openMD("prasadham")} sub="next rota days"/>
        </div>
      </DashSection>

      {/* ── Unfilled weeks ── */}
      <DashSection title="Rota cover · next 3 months">
        {unfilled.length > 0 ? (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-4 space-y-3">
            <div className="flex items-start gap-3">
              <span className="text-2xl leading-none">⚠️</span>
              <div className="flex-1 min-w-0">
                <div className="font-semibold text-red-700">{unfilled.length} rota day{unfilled.length>1?"s":""} without a Rota Lead</div>
                <div className="text-red-500 text-sm">{upDays.length - unfilled.length} of {upDays.length} have a Rota Lead</div>
              </div>
              <button onClick={()=>setTab("Rota Calendar")} className="text-xs bg-red-600 text-white px-3 py-2 rounded-lg font-semibold hover:bg-red-700 flex-shrink-0">Fill now →</button>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {unfilled.map(g => (
                <span key={g.day} className="text-xs bg-white border border-red-200 text-red-700 rounded-lg px-2 py-1 font-medium">
                  {new Date(g.date).toLocaleDateString("en-GB",{day:"numeric",month:"short"})}{g.slots.filter(s => s.isSpecial).map(s => " ⭐ " + s.label).join("")}
                </span>
              ))}
            </div>
          </div>
        ) : (
          tbc.length > 0 ? (
          <button onClick={()=>setTab("Rota Calendar")} className="w-full text-left bg-amber-50 border border-amber-200 rounded-2xl px-4 py-3 flex items-center gap-3 hover:bg-amber-100">
            <span className="text-2xl">⏳</span>
            <span className="flex-1 min-w-0 text-sm">
              <span className="block font-semibold text-amber-800">All {upDays.length} rota days have a Rota Lead</span>
              <span className="block text-amber-700">{tbc.length} of them {tbc.length === 1 ? "is" : "are"} not confirmed yet — Rota Lead or Secondary to agree, or no Secondary</span>
            </span>
            <span className="text-amber-400 text-lg flex-shrink-0">›</span>
          </button>
          ) : (
          <div className="bg-emerald-50 border border-emerald-200 rounded-2xl px-4 py-3 flex items-center gap-3">
            <span className="text-2xl">🎉</span>
            <span className="font-semibold text-emerald-700 text-sm">All {upDays.length} rota days in the next 3 months have a Rota Lead and are confirmed</span>
          </div>
          )
        )}
      </DashSection>
    </div>
  );
}
