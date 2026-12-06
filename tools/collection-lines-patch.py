# Rota day: "Pooja items collection" (CB / Rota Lead / Secondary / someone else) and
# "Prasadham collection" (from the prasadham provider's record) — edit panel, Session Details,
# dashboard Next Rota card and its WhatsApp message.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)

# helpers
sub('''const sankalpamText = sp =>''', '''// Who collects the pooja items for a rota day: rotas[key].poojaItemsBy = "cb" | "lead" | "secondary" | "other" (+ poojaItemsOther)
const POOJA_ITEMS_BY = [["cb", "CB"], ["lead", "Rota Lead"], ["secondary", "Secondary"], ["other", "Someone else"]];
const poojaItemsText = (r, nameOf) => { r = r || {}; const by = r.poojaItemsBy;
  if (by === "cb") return "CB";
  if (by === "lead") { const n = r.lead && nameOf(r.lead); return n ? n + " (Rota Lead)" : "Rota Lead"; }
  if (by === "secondary") { const n = (r.secondary || []).map(nameOf).filter(x => x && x !== "—").join(", "); return n ? n + " (Secondary)" : "Secondary"; }
  if (by === "other") return (r.poojaItemsOther || "").trim() || "Someone else";
  return ""; };
const prasadhamCollection = (r, prasadham) => { const pv = (r || {}).prasadhamId ? (prasadham || []).find(p => p.id === r.prasadhamId) : null; return pv && pv.collection ? pv.collection : ""; };
const sankalpamText = sp =>''')

# edit panel: after the Priest / Prasadham grid
sub('''              {local.prasadhamId && (
                <p className="text-xs text-amber-600 font-medium mt-1.5 px-1">
                  ✓ {(prasadham.find(function(p){return p.id===local.prasadhamId;})||{}).name||""}
                </p>
              )}
            </div>
          </div>''',
'''              {local.prasadhamId && (
                <p className="text-xs text-amber-600 font-medium mt-1.5 px-1">
                  ✓ {(prasadham.find(function(p){return p.id===local.prasadhamId;})||{}).name||""}
                  {prasadhamCollection(local, prasadham) && <span className="text-slate-500 font-normal"> · Prasadham collection: {prasadhamCollection(local, prasadham)}</span>}
                </p>
              )}
            </div>
          </div>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-semibold text-slate-500 block mb-1.5">🛍 Pooja items collection</label>
              <select value={local.poojaItemsBy||""} onChange={e=>setLocal({...local,poojaItemsBy:e.target.value})}
                className="w-full border border-slate-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white">
                <option value="">— Not set</option>
                {POOJA_ITEMS_BY.map(function(o){return <option key={o[0]} value={o[0]}>{o[1]}</option>;})}
              </select>
              {local.poojaItemsBy === "other" && <input value={local.poojaItemsOther||""} onChange={e=>setLocal({...local,poojaItemsOther:e.target.value})}
                placeholder="Who collects the pooja items" className="mt-2 w-full border border-slate-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white"/>}
              {local.poojaItemsBy && local.poojaItemsBy !== "other" && (
                <p className="text-xs text-indigo-600 font-medium mt-1.5 px-1">✓ {poojaItemsText(local, function(id){ return (members.find(function(m){return m.id===id;})||{}).name||""; })}</p>)}
            </div>
          </div>''')

# Session Details (rota lead view)
sub('''            <div className="grid md:grid-cols-3 gap-4">
              <div>
                <p className="text-xs font-semibold text-slate-400 mb-1">🔔 Priest</p>''',
'''            <div className="grid md:grid-cols-4 gap-4">
              <div>
                <p className="text-xs font-semibold text-slate-400 mb-1">🛍 Pooja items collection</p>
                <p className="font-semibold text-slate-800 text-sm">{poojaItemsText(rota, function(id){ return (members.find(function(m){return m.id===id;})||{}).name||""; }) || "—"}</p>
              </div>
              <div>
                <p className="text-xs font-semibold text-slate-400 mb-1">🔔 Priest</p>''')
sub('''                <p className="text-xs font-semibold text-slate-400 mb-1">🏦 Collection Method</p>''',
'''                <p className="text-xs font-semibold text-slate-400 mb-1">📦 Prasadham collection</p>''')

# Dashboard card + message
sub('''        const sankalpamSp = bookedSponsors.filter(sp => sankalpamText(sp));''',
'''        const sankalpamSp = bookedSponsors.filter(sp => sankalpamText(sp));
        const itemsBy = poojaItemsText(r, getName);
        const prasCollect = prasadhamCollection(r, prasadham);''')
sub('''                  if (prasadhamProvider) lines.push("🍛 Prasadham: "+prasadhamProvider);''',
'''                  if (prasadhamProvider) lines.push("🍛 Prasadham: "+prasadhamProvider);
                  if (itemsBy)           lines.push("🛍 Pooja items collection: "+itemsBy);
                  if (prasCollect)       lines.push("📦 Prasadham collection: "+prasCollect);''')
sub('''                      <span className="font-semibold text-amber-700 text-sm">{prasadhamProvider}</span>
                    </div>
                  )}''',
'''                      <span className="font-semibold text-amber-700 text-sm">{prasadhamProvider}</span>
                    </div>
                  )}
                  {itemsBy && (
                    <div className="flex items-center gap-2">
                      <span className="text-slate-400 text-xs font-medium">🛍 Pooja items collection</span>
                      <span className="font-semibold text-slate-700 text-sm">{itemsBy}</span>
                    </div>
                  )}
                  {prasCollect && (
                    <div className="flex items-center gap-2">
                      <span className="text-slate-400 text-xs font-medium">📦 Prasadham collection</span>
                      <span className="font-semibold text-slate-700 text-sm">{prasCollect}</span>
                    </div>
                  )}''')
sub('''<Field label="Collection Method" value={form.collection} onChange={v=>setForm({...form,collection:v})} placeholder="e.g. Cash, Bank Transfer"/>''', '''<Field label="Prasadham collection" value={form.collection} onChange={v=>setForm({...form,collection:v})} placeholder="e.g. Delivered to the temple, or collect from their house"/>''')
open(p, "w").write(s)
print("ok")
