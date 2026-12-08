# Next Rota card: Prasadham and "Prasadham collected by" side by side, Temple bag at (last week's Rota Lead),
# Pooja items collection last. Same order in the WhatsApp message.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''        const prasCollect = prasadhamCollection(r, prasadham);''', '''        const prasCollect = prasadhamCollection(r, prasadham);
        // The temple bag stays with the last Rota Lead until this rota: the latest earlier rota day with a lead
        const bagSlot = allSlots.filter(s => ymdOf(s.date) < nextDateStr && (rotas[s.key] || {}).lead).slice(-1)[0];
        const bagAt = bagSlot ? getName(rotas[bagSlot.key].lead) + "'s" : "";   // "Ramki's"''')
sub('''                  if (prasadhamProvider) lines.push("🍛 Prasadham: "+prasadhamProvider);
                  if (itemsBy)           lines.push("🛍 Pooja items to be collected by: "+itemsBy);
                  if (prasCollect)       lines.push("📦 Prasadham collection: "+prasCollect);''',
'''                  if (prasadhamProvider) lines.push("🍛 Prasadham: "+prasadhamProvider);
                  if (prasCollect)       lines.push("📦 Prasadham collection: "+prasCollect);
                  if (bagAt)             lines.push("👜 Temple Bag At: "+bagAt);
                  if (itemsBy)           lines.push("🛍 Pooja items to be collected by: "+itemsBy);''')
sub('''                    prasadhamProvider && ["🍛", "Prasadham", "Prasadham", <span className="font-semibold text-amber-700">{prasadhamProvider}</span>],
                    itemsBy && ["🛍", "Pooja items by", "Pooja items to be collected by", <span className="font-semibold text-slate-700">{itemsBy}</span>],
                    prasCollect && ["📦", "Collection", "Prasadham collection", <span className="font-semibold text-slate-700">{prasCollect}</span>],''',
'''                    prasadhamProvider && ["🍛", "Prasadham", "Prasadham", <span className="font-semibold text-amber-700">{prasadhamProvider}</span>],
                    prasCollect && ["📦", "Collection", "Prasadham collection", <span className="font-semibold text-slate-700">{prasCollect}</span>],
                    bagAt && ["👜", "Temple Bag At", "Temple Bag At", <span className="font-semibold text-slate-700">{bagAt}</span>],
                    itemsBy && ["🛍", "Pooja items by", "Pooja items to be collected by", <span className="font-semibold text-slate-700">{itemsBy}</span>],''')
open(p, "w").write(s); print("ok")
