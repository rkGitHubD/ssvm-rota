# Donor master + revenue streams: Temple Admin → 🧾 Donors (everyone who gives, across the four
# streams), Finance → Revenue streams (which budget line each stream counts towards), every
# stream's money counted in budgets, donor names suggested on standing orders and Rota Report donations.
import sys, os
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:90]); s = s.replace(old, new)
jsx = open(os.path.join(os.path.dirname(__file__), "donor-master.jsx")).read()
sub("function DonorBook({", jsx + "\nfunction DonorBook({")

# ── budgets: every stream counts towards a line ──
a = s.index("function budgetFunding(sponsorships = [], budgets = [], rotaSheets = [], sevas = [], standingOrders = []) {")
b = s.index("const lineName = l =>", a)
s = s[:a] + '''function budgetFunding(sponsorships = [], budgets = [], rotaSheets = [], sevas = [], standingOrders = [], opts = {}) {
  const { specials = [], hundi = [], config = {} } = opts || {};
  const by = {};
  const put = (budgetId, lineId, row) => {
    const f = by[budgetId] = by[budgetId] || { total:0, rows:[], lines:{} };
    f.total += row.amount; f.rows.push({ ...row, lineId: lineId || "" });
    if (lineId) f.lines[lineId] = (f.lines[lineId] || 0) + row.amount;
  };
  const lineOf = (b, cat) => cat ? (b.lines || []).find(l => l.cat === cat) : null;
  // An occasion's own budget first, then the line of that year's yearly budget
  const place = (row, cat, specialKey) => {
    const ob = specialKey ? budgets.find(x => x.kind !== "yearly" && x.specialKey === specialKey) : null;
    if (ob) { const l = lineOf(ob, cat) || (ob.lines || [])[0]; return put(ob.id, l ? l.id : "", row); }
    if (!cat) return;
    const yb = budgets.find(x => x.kind === "yearly" && x.year === parseInt(String(row.first).slice(0, 4))); if (!yb) return;
    const l = lineOf(yb, cat); put(yb.id, l ? l.id : "", row);
  };
  revenueRows({ sponsorships, rotaSheets, hundi, standingOrders, specials }).forEach(r => {
    if (!r.amount) return;
    const row = { donor:r.donor || "—", item:r.item + (r.occasion ? " · " + r.occasion : ""), amount:r.amount, source:r.source, stream:r.stream, first:r.date };
    if (r.kind === "sponsor" && (r.budgetLinks || []).length) return r.budgetLinks.forEach(l => { const amt = parseFloat(l.amount) || 0;
      if (amt) put(l.budgetId, l.lineId, { ...row, amount:amt }); });
    const cat = r.kind === "service" ? serviceBudgetCat(sevas.find(x => x.id === r.serviceId)) : streamCat(config, r.stream);
    place(row, cat, r.specialKey);
  });
  return by;
}
''' + s[b:]
sub('''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas, standingOrders);
  const budgetCostT''', '''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas, standingOrders, { specials, hundi, config });
  const budgetCostT''')
sub('''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas, standingOrders);
  const list = budgets''', '''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas, standingOrders, { specials, hundi, config });
  const list = budgets''')
sub('''.filter(r => r.source === "Rota Report").reduce((x, r) => x + r.amount, 0), 0);''',
    '''.filter(r => r.source === "Rota Report" || r.source === "Hundi").reduce((x, r) => x + r.amount, 0), 0);''')
sub('''generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[], fbQuestions=FB_BLANK, sevas=[], standingOrders=[] }) {''',
    '''generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[], fbQuestions=FB_BLANK, sevas=[], standingOrders=[], specials=[] }) {''')
sub('''{subTab==="Dashboard"    && <Dashboard generalOffers={generalOffers}''', '''{subTab==="Dashboard"    && <Dashboard specials={specials} generalOffers={generalOffers}''')

# ── Master Data: Donors section; Finance gets the streams panel ──
sub('''keys:["bookings","finance","services","sponsorships",''', '''keys:["donors","bookings","finance","services","sponsorships",''')
sub('''  { key:"sponsorships", label:"🤝 Sponsorships",    desc:"Donors & schedules" },''',
    '''  { key:"donors",       label:"🧾 Donors",          desc:"Everyone who gives" },
  { key:"sponsorships", label:"🤝 Sponsorships",    desc:"Donors & schedules" },''')
sub('''      {section==="sponsorships" && <MDSponsorships''', '''      {section==="donors"       && <MDDonors donors={donors} upDonors={upDonors} sponsorships={sponsorships} upSponsorships={upSponsorships} standingOrders={standingOrders} upStandingOrders={upStandingOrders} rotaSheets={rotaSheets} hundi={hundi} specials={specials} config={config} showToast={showToast}/>}
      {section==="sponsorships" && <MDSponsorships''')
sub('''sevas={sevas} standingOrders={standingOrders} upStandingOrders={upStandingOrders}/>}
      {section==="services"''', '''sevas={sevas} standingOrders={standingOrders} upStandingOrders={upStandingOrders} upConfig={upConfig} donors={donors} upDonors={upDonors}/>}
      {section==="services"''')
sub('''specials=[], config={}, sevas=[], standingOrders=[], upStandingOrders }) {''', '''specials=[], config={}, sevas=[], standingOrders=[], upStandingOrders, upConfig, donors=[], upDonors }) {''')
sub('''    <StandingOrdersPanel list={standingOrders} upList={upStandingOrders} showToast={showToast}/></>;''',
    '''    <StandingOrdersPanel list={standingOrders} upList={upStandingOrders} showToast={showToast} donors={donors} upDonors={upDonors}/>
    <RevenueStreamsPanel config={config} upConfig={upConfig} budgets={budgets} showToast={showToast} rows={revenueRows({ sponsorships, rotaSheets, hundi, standingOrders, specials })}/></>;''')

# ── Standing orders: pick a donor; a new name joins the donor list ──
sub('''function StandingOrdersPanel({ list = [], upList, showToast }) {''', '''function StandingOrdersPanel({ list = [], upList, showToast, donors = [], upDonors }) {''')
sub('''    upList(f.id ? list.map(o => o.id === f.id ? rec : o) : [...list, rec]);
    setForm(null);''', '''    upList(f.id ? list.map(o => o.id === f.id ? rec : o) : [...list, rec]);
    if (upDonors && !donorIndex(donors)(f.name)) upDonors([...donors, { id: uid(), name: f.name }].sort((a, b) => a.name.localeCompare(b.name)));
    setForm(null);''')
sub('''<label className={lbl + " col-span-2"}>Name *<input value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} className={ic} autoFocus/></label>''',
    '''<label className={lbl + " col-span-2"}>Name *<input value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} className={ic} autoFocus list="so-donors"/>
              <datalist id="so-donors">{donors.map(d => <option key={d.id || d.name} value={d.name}/>)}</datalist>
              <span className="font-normal text-[10px] text-slate-400">{form.name.trim() ? (donorIndex(donors)(form.name) ? "✓ In the donor list" : "New — will be added to the donor list") : "Pick from the donor list or type a new name"}</span></label>''')

# ── Rota Report donations: suggest known donors ──
sub('''          <input value={donor.name||""} onChange={function(e){onDonor("orderName",e.target.value);}} disabled={isClosed||open}
            placeholder={nameLabel}''', '''          {props.sankalpam && <datalist id="rr-donors">{DONOR_BOOK.list.map(function(d){ return <option key={d.id||d.name} value={d.name}/>; })}</datalist>}
          <input value={donor.name||""} onChange={function(e){onDonor("orderName",e.target.value);}} disabled={isClosed||open} list={props.sankalpam ? "rr-donors" : undefined}
            placeholder={nameLabel}''')
open(p, "w").write(s)
print("ok")
