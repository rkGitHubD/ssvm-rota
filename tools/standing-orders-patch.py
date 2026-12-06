# Finance → 🏦 Monthly standing orders (component in tools/standing-orders.jsx).
# App data "rota-standingorders". Months count towards the yearly budget's Running
# expenses line as they go by; Dashboard → Temple gets a Standing orders tile.
import sys, os
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)
comp = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "standing-orders.jsx"), encoding="utf-8").read()
sub('''// ─── Supabase DB helper ''', comp + '''// ─── Supabase DB helper ''')
# data wiring
sub('''  const [poster,        setPoster]        = useState({});''', '''  const [poster,        setPoster]        = useState({});
  const [standingOrders, setStandingOrders] = useState([]);''')
sub('''  const upPoster       = v => { setPoster(v);       DB.set("rota-poster",       v); };''', '''  const upPoster       = v => { setPoster(v);       DB.set("rota-poster",       v); };
  const upStandingOrders = v => { setStandingOrders(v); DB.set("rota-standingorders", v); };''')
sub('''    setPoster(LS.get("rota-poster", {}));''', '''    setPoster(LS.get("rota-poster", {}));
    setStandingOrders(LS.get("rota-standingorders", []));''')
sub('''        setPoster(g("rota-poster", {}));''', '''        setPoster(g("rota-poster", {}));
        setStandingOrders(g("rota-standingorders", []));''')
sub('''"rota-poster":setPoster };''', '''"rota-poster":setPoster, "rota-standingorders":setStandingOrders };''')
sub('''budgets,fbQuestions,donors,poster}}/>}''', '''budgets,fbQuestions,donors,poster,standingOrders}}/>}''')
sub('''    "rota-poster":       allData.poster,''', '''    "rota-poster":       allData.poster,
    "rota-standingorders": allData.standingOrders,''')
a = s.index('{subTab==="Master Data"  && <MasterData '); b = s.index("/>}", a)
s = s[:a] + s[a:b] + " standingOrders={standingOrders} upStandingOrders={upStandingOrders}" + s[b:]
sub('''donors=[], upDonors, poster={}, upPoster })''', '''donors=[], upDonors, poster={}, upPoster, standingOrders=[], upStandingOrders })''')
sub('''specials={specials} config={config} sevas={sevas}/>''', '''specials={specials} config={config} sevas={sevas} standingOrders={standingOrders} upStandingOrders={upStandingOrders}/>''')
sub('''function MDFinance({ rotaSheets=[], hundi=[], upHundi, showToast, generalOffers=[], budgets=[], upBudgets, sponsorships=[], upSponsorships, specials=[], config={}, sevas=[] }) {''',
    '''function MDFinance({ rotaSheets=[], hundi=[], upHundi, showToast, generalOffers=[], budgets=[], upBudgets, sponsorships=[], upSponsorships, specials=[], config={}, sevas=[], standingOrders=[], upStandingOrders }) {''')
a = s.index("  var budgetPanel = <BudgetsPanel "); b = s.index("/>;", a)
s = s[:a] + "  var budgetPanel = <><BudgetsPanel " + s[a + len("  var budgetPanel = <BudgetsPanel "):b] + ''' standingOrders={standingOrders}/>
    <StandingOrdersPanel list={standingOrders} upList={upStandingOrders} showToast={showToast}/></>;''' + s[b + 3:]
sub('''function BudgetsPanel({ budgets = [], upBudgets, sponsorships = [], upSponsorships, specials = [], rotaSheets = [], hundi = [], config = {}, showToast, sevas = [] }) {''',
    '''function BudgetsPanel({ budgets = [], upBudgets, sponsorships = [], upSponsorships, specials = [], rotaSheets = [], hundi = [], config = {}, showToast, sevas = [], standingOrders = [] }) {''')
sub('''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas);''', '''  const funding = budgetFunding(sponsorships, budgets, rotaSheets, sevas, standingOrders);''', 2)
# funding: standing order months so far
sub('''function budgetFunding(sponsorships = [], budgets = [], rotaSheets = [], sevas = []) {''', '''function budgetFunding(sponsorships = [], budgets = [], rotaSheets = [], sevas = [], standingOrders = []) {''')
sub('''    put(b.id, line ? line.id : "", { donor:dn.name || "—", item:dn.purpose || "Service", amount:amt, source:"Rota Sheet", first: dn.date || localDay(new Date(sh.date)) });
  }));
  return by;''', '''    put(b.id, line ? line.id : "", { donor:dn.name || "—", item:dn.purpose || "Service", amount:amt, source:"Rota Sheet", first: dn.date || localDay(new Date(sh.date)) });
  }));
  // Standing orders: each month gone by (this month included) counts for that year
  const nowYm = localDay(new Date()).slice(0, 7);
  budgets.filter(b => b.kind === "yearly").forEach(b => {
    const line = (b.lines || []).find(l => l.cat === "Running expenses");
    standingOrders.forEach(o => { const n = soMonths(o, b.year, nowYm), amt = soAmt(o);
      if (n) put(b.id, line ? line.id : "", { donor:o.name, item:"Standing order · " + n + " month" + (n === 1 ? "" : "s") + " × " + gbpRate(amt), amount:n * amt, source:"Standing order", first:(o.from || "") + "-01" }); });
  });
  return by;''')
# dashboard
sub('''generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[], fbQuestions=FB_BLANK, sevas=[] }) {''',
    '''generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[], fbQuestions=FB_BLANK, sevas=[], standingOrders=[] }) {''')
sub('''itineraries={itineraries} fbQuestions={fbQuestions} sevas={sevas}/>''', '''itineraries={itineraries} fbQuestions={fbQuestions} sevas={sevas} standingOrders={standingOrders}/>''')
sub('''      <DashSection title="Temple">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5 md:gap-3">''', '''      <DashSection title="Temple">
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-2.5 md:gap-3">''')
sub('''            onClick={()=>openMD("finance")} sub={budgetCostT ? gbp0(budgetGot) + " of " + gbp0(budgetCostT) + " funded" : "No budgets set"}/>''',
    '''            onClick={()=>openMD("finance")} sub={budgetCostT ? gbp0(budgetGot) + " of " + gbp0(budgetCostT) + " funded" : "No budgets set"}/>
          {(() => { const t = soTrend(standingOrders), yt = standingOrders.reduce((s, o) => s + soMonths(o, yr) * soAmt(o), 0);
            return <Kpi label="Standing orders" onClick={()=>openMD("finance")} tone={t.dir === "down" ? "amber" : "green"}
              value={<>{gbp0(t.now)}<span className="text-xs font-semibold text-slate-500">/month</span> <span className={"text-base " + (t.dir === "up" ? "text-emerald-600" : t.dir === "down" ? "text-red-600" : "text-slate-400")} title="Compared with last month">{t.dir === "up" ? "▲" : t.dir === "down" ? "▼" : "▬"}</span></>}
              sub={<>{t.donors} {t.donors === 1 ? "person" : "people"} · {gbp0(yt)} in {yr}<br/><SoTrend t={t} small/></>}/>; })()}''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
