# Next Rota card: "To buy for temple" = the To Buy field of the last Rota Report before this rota ("None" if blank or no report).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''        const bagAt = bagSlot ?''', '''        const lastSheet = rotaSheets.filter(sh => sh.date && ymdOf(sh.date) < nextDateStr).sort((a, b) => ymdOf(a.date).localeCompare(ymdOf(b.date))).slice(-1)[0];
        const toBuy = (((lastSheet || {}).toBuy) || "").split(/\\n+/).map(x => x.trim()).filter(Boolean).join(", ") || "None";
        const bagAt = bagSlot ?''')
sub('''                  if (itemsBy)           lines.push("🛍 Pooja items collected by: "+itemsBy);''',
    '''                  if (itemsBy)           lines.push("🛍 Pooja items collected by: "+itemsBy);
                  lines.push("🛒 To buy for temple: "+toBuy);''')
sub('''                    itemsBy && ["🛍", "Pooja items collected by", "Pooja items collected by", <span className="font-semibold text-slate-700">{itemsBy}</span>],''',
    '''                    itemsBy && ["🛍", "Pooja items collected by", "Pooja items collected by", <span className="font-semibold text-slate-700">{itemsBy}</span>],
                    ["🛒", "To buy for temple", "To buy for temple", toBuy === "None" ? <span className="text-slate-400">None</span> : <span className="font-semibold text-rose-700">{toBuy}</span>],''')
open(p, "w").write(s); print("ok")
