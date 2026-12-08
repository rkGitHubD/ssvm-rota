# Finance: Rota Report income & expenses and every box below it fold (closed at start, FinFold);
# Revenue streams tiles: Standing orders, Sponsorships, Weekly rota, Hundi, Gift Aid, Big occasions (right-most).
# Hundi is its own stream; Gift Aid (25% of gift-aided Rota Report donations) is income too.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, scope=None):
    global s
    assert s.count(old) == 1, old[:90]; s = s.replace(old, new)

# 1. streams
sub('''  { key:"occasion", icon:"🪔", label:"Big & special occasions", short:"Occasion",       where:"Rota Reports on special occasion days" },
  { key:"sponsor",  icon:"🤝", label:"Sponsorships",            short:"Sponsorship",    where:"Temple Admin → Sponsorships" },
];''', '''  { key:"sponsor",  icon:"🤝", label:"Sponsorships",            short:"Sponsorship",    where:"Temple Admin → Sponsorships" },
  { key:"hundi",    icon:"🏺", label:"Hundi",                   short:"Hundi",          where:"Hundi counts and Rota Report hundi" },
  { key:"giftaid",  icon:"🇬🇧", label:"Gift Aid",               short:"Gift Aid",       where:"25% claim on gift-aided Rota Report donations" },
  { key:"occasion", icon:"🪔", label:"Big & special occasions", short:"Occasion",       where:"Rota Reports on special occasion days" },
];''')
sub('''  { key:"so",       icon:"🏦", label:"Monthly standing orders", short:"Standing order", where:"Finance → Monthly standing orders" },
  { key:"rota",     icon:"📋", label:"Weekly rota",             short:"Weekly rota",    where:"Archana, donations and hundi on the Rota Report" },
''', '''  { key:"so",       icon:"🏦", label:"Monthly standing orders", short:"Standing order", where:"Finance → Monthly standing orders" },
''')
sub('''  { key:"sponsor",  icon:"🤝", label:"Sponsorships",            short:"Sponsorship",    where:"Temple Admin → Sponsorships" },
  { key:"hundi",''', '''  { key:"sponsor",  icon:"🤝", label:"Sponsorships",            short:"Sponsorship",    where:"Temple Admin → Sponsorships" },
  { key:"rota",     icon:"📋", label:"Weekly rota",             short:"Weekly rota",    where:"Archana and donations on the Rota Report" },
  { key:"hundi",''')
# hundi / gift aid count where the weekly rota counts, unless set on their own
sub('''const streamCat = (config, k) => { const v = ((config || {}).revenueStreams || {})[k]; return v === undefined ? SERVICE_BUDGET_DEFAULT : v; };''',
'''const streamCat = (config, k) => { const v = ((config || {}).revenueStreams || {})[k]; return v === undefined ? (k === "hundi" || k === "giftaid" ? streamCat(config, "rota") : SERVICE_BUDGET_DEFAULT) : v; };''')
sub('''      rows.push({ ...on, kind:dn.serviceId ? "service" : "donation", date:dn.date || day, donor:(dn.name || "").trim(), contact:dn.contact || "",
        item:dn.serviceId ? (dn.purpose || "Service") : "Donation" + (dn.purpose && dn.purpose !== "General" ? " · " + dn.purpose : ""), amount:a, source:"Rota Report", serviceId:dn.serviceId || "" }); });
    const oh = parseFloat((sh.hundi || {}).amount || 0);
    if (oh) rows.push({ ...on, kind:"hundi", date:day, donor:"", item:"Hundi", amount:oh, source:"Hundi" }); });
  hundi.forEach(h => { const a = parseFloat(h.amount) || 0; if (!a || !h.date) return; const day = String(h.date).slice(0, 10);
    rows.push({ ...onDay(day), kind:"hundi", date:day, donor:"", item:"Hundi", amount:a, source:"Hundi" }); });''',
'''      rows.push({ ...on, kind:dn.serviceId ? "service" : "donation", date:dn.date || day, donor:(dn.name || "").trim(), contact:dn.contact || "",
        item:dn.serviceId ? (dn.purpose || "Service") : "Donation" + (dn.purpose && dn.purpose !== "General" ? " · " + dn.purpose : ""), amount:a, source:"Rota Report", serviceId:dn.serviceId || "" });
      if (dn.giftAid) rows.push({ ...on, stream:"giftaid", kind:"giftaid", date:dn.date || day, donor:"", item:"Gift Aid claim · " + (dn.name || "").trim(), amount:Math.round(a * 25) / 100, source:"Gift Aid (HMRC)" }); });
    const oh = parseFloat((sh.hundi || {}).amount || 0);
    if (oh) rows.push({ ...on, stream:"hundi", kind:"hundi", date:day, donor:"", item:"Hundi", amount:oh, source:"Hundi" }); });
  hundi.forEach(h => { const a = parseFloat(h.amount) || 0; if (!a || !h.date) return; const day = String(h.date).slice(0, 10);
    rows.push({ ...onDay(day), stream:"hundi", kind:"hundi", date:day, donor:"", item:"Hundi", amount:a, source:"Hundi" }); });''')
sub('''      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
        {REVENUE_STREAMS.map(''', '''      <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-6 gap-2">
        {REVENUE_STREAMS.map(''')

# 2. FinFold
sub('''function MDFinance({''', '''// A Finance box that opens and closes (closed at start)
function FinFold({ title, sub, right, border = "border-slate-200", children }) {
  const [open, setOpen] = useState(false);
  return (
    <div className={"bg-white rounded-2xl border shadow-sm " + border}>
      <button onClick={()=>setOpen(!open)} className="w-full flex items-center gap-2 px-4 py-3 text-left">
        <span className={"text-slate-400 text-xs transition-transform " + (open ? "rotate-90" : "")}>▶</span>
        <span className="flex-1 min-w-0"><span className="block text-xs font-bold text-slate-500 uppercase tracking-wider">{title}</span>
          {sub && <span className="block text-[11px] text-slate-400">{sub}</span>}</span>
        {right != null && <span className="text-sm font-black text-slate-700 whitespace-nowrap">{right}</span>}
      </button>
      {open && <div className="px-4 pb-4 space-y-3">{children}</div>}
    </div>
  );
}

function MDFinance({''')
sub('''      {/* Month filter */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-2">
        <div>
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">💷 Rota Report income &amp; expenses</h3>
          <p className="text-xs text-slate-400 mt-0.5">''', '''      {/* Month filter */}
      <FinFold title={<>💷 Rota Report income &amp; expenses</>} sub={(filterMonth === "all" ? "All time" : (months.find(function(m){ return m.key === filterMonth; }) || {}).label) + " · income " + fmt(totalIncome) + " · expenses " + fmt(totalExpenses)} right={fmt(netRevenue)}>
        <div>
          <p className="text-xs text-slate-400">''')
sub('''      </div>
      </div>

      {/* Payment method breakdown */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5">
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-4">💳 By Payment Method</h3>
        <div className="overflow-x-auto">''', '''      </div>
      </FinFold>

      {/* Payment method breakdown */}
      <FinFold title="💳 By Payment Method" sub="Cash, card and online" right={fmt(totalIncome)}>
        <div className="overflow-x-auto">''')
sub('''          </table>
        </div>
      </div>

      {/* Balance sheet ledger */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-3 border-b border-slate-100 flex items-center justify-between">
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">📒 Balance Sheet — Session by Session</h3>
          <span className="text-xs text-slate-400">{sorted.length} sessions{hundiShown.length ? " · "+hundiShown.length+" hundi counts" : ""}</span>
        </div>
        <div className="overflow-x-auto">''', '''          </table>
        </div>
      </FinFold>

      {/* Balance sheet ledger */}
      <FinFold title="📒 Balance Sheet — Session by Session" sub={sorted.length + " sessions" + (hundiShown.length ? " · " + hundiShown.length + " hundi counts" : "")} right={fmt(netRevenue)}>
        <div className="overflow-x-auto -mx-4">''')
sub('''          </table>
        </div>
      </div>
      {hundiPanel}''', '''          </table>
        </div>
      </FinFold>
      {hundiPanel}''')

# 3. Hundi
a = s.index("function HundiCollections("); b = s.index("\n}\n", a)
h = s[a:b]
def hs(o, n):
    global h; assert h.count(o) == 1, o[:80]; h = h.replace(o, n)
hs('''    <div className="bg-white rounded-2xl border border-emerald-200 shadow-sm p-5 space-y-3">
      <div className="flex items-center gap-3 flex-wrap">
        <div className="flex-1">
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">🏺 Hundi collections</h3>
          <p className="text-xs text-slate-400 mt-0.5">Cash from the hundi, counted now and then. Each count is added to income and the balance sheet.</p>
        </div>
        <div className="text-right"><div className="text-xs text-slate-400">Total shown</div><div className="text-lg font-black text-emerald-700">£{total.toFixed(2)}</div></div>''',
'''    <FinFold title="🏺 Hundi collections" sub={shown.length + " count" + (shown.length === 1 ? "" : "s") + " shown"} right={"£" + total.toFixed(2)} border="border-emerald-200">
      <div className="flex items-center gap-3 flex-wrap">
        <p className="flex-1 text-xs text-slate-400">Cash from the hundi, counted now and then. Each count is added to income and the balance sheet.</p>''')
assert h.endswith("    </div>\n  );"), h[-40:]
h = h[:-len("    </div>\n  );")] + "    </FinFold>\n  );"
s = s[:a] + h + s[b:]

# 4. Gift Aid
a = s.index("function GiftAidPanel("); b = s.index("\n}\n", a)
g = s[a:b]
def gs(o, n):
    global g; assert g.count(o) == 1, o[:80]; g = g.replace(o, n)
gs('''    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-3">
      <div className="flex items-center gap-3 flex-wrap">
        <div className="flex-1">
          <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider">🇬🇧 Gift Aid report</h3>
          <p className="text-xs text-slate-400 mt-0.5">''', '''    <FinFold title="🇬🇧 Gift Aid report" sub={rows.length + " donation" + (rows.length !== 1 ? "s" : "") + " · £" + total.toFixed(2)} right={"Claim £" + (total * 0.25).toFixed(2)}>
      <div className="flex items-center gap-3 flex-wrap">
        <div className="flex-1">
          <p className="text-xs text-slate-400">''')
assert g.endswith("    </div>\n  );"), g[-40:]
g = g[:-len("    </div>\n  );")] + "    </FinFold>\n  );"
s = s[:a] + g + s[b:]
open(p, "w").write(s)
print("ok")
