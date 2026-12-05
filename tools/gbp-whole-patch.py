# Money in budgets, sponsorships and the dashboard: British style, whole pounds,
# rounded up, with thousands commas (£18,232). Unit rates keep pence when they
# have any (52 weeks × £1.50), so the sums still read right. Rota Sheet cash
# reports keep pence.
import sys, re
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)
up = '''// Whole pounds, rounded up (to the penny first, so £120.0000001 stays £120)
const ceilGBP = n => Math.ceil(Math.round((n || 0) * 100) / 100 - 1e-9);'''
sub('''const gbp0 = n => (n < 0 ? "−£" : "£") + Math.abs(Math.round(n || 0)).toLocaleString("en-GB");''',
    up + '''
const gbp0 = n => { const v = ceilGBP(n); return (v < 0 ? "−£" : "£") + Math.abs(v).toLocaleString("en-GB"); };
// A unit rate: whole pounds when it is whole, else with pence (£1.50)
const gbpRate = n => { const v = Math.round((n || 0) * 100) / 100; return "£" + v.toLocaleString("en-GB", { minimumFractionDigits: v % 1 ? 2 : 0, maximumFractionDigits: 2 }); };''')
sub('''const gbp2 = n => "£" + (n || 0).toFixed(2);''', '''const gbp2 = n => gbp0(n);''')
sub('''gbp2(parseFloat(l.rate) || 0), gbp2(lineCost(l))]''', '''gbpRate(parseFloat(l.rate) || 0), gbp2(lineCost(l))]''')
# details row: "qty unit × rate"
i = s.index('''{(parseFloat(l.qty) || 0)} {unitOf(k, l.qty)} × {gbp2(pars''')
sub(s[i:i+80], s[i:i+80].replace("× {gbp2(pars", "× {gbpRate(pars"))
# sponsorships: amounts on screen and in the PDFs
sub('''Split between budgets: £{linked.toFixed(2)} of £{(parseFloat(f.amount) || 0).toFixed(2)}''', '''Split between budgets: {gbp0(linked)} of {gbp0(parseFloat(f.amount) || 0)}''')
sub('''· £{parseFloat(l.amount || 0).toFixed(2)}</span>''', '''· {gbp0(parseFloat(l.amount || 0))}</span>''')
sub('''<td className="px-2 py-2 text-right font-semibold">{parseFloat(r.amount||0).toFixed(2)}</td>''', '''<td className="px-2 py-2 text-right font-semibold">{gbp0(parseFloat(r.amount||0))}</td>''')
sub('''<td className="px-2 py-2 text-right">{parseFloat(r.amount||0).toFixed(2)}</td>''', '''<td className="px-2 py-2 text-right">{gbp0(parseFloat(r.amount||0))}</td>''')
sub('''"£"+rep.reduce((t,r)=>t+parseFloat(r.amount||0),0).toFixed(2)''', '''gbp0(rep.reduce((t,r)=>t+parseFloat(r.amount||0),0))''')
sub('''escHtml(r.item), parseFloat(r.amount || 0).toFixed(2), cap(r.frequency)''', '''escHtml(r.item), gbp0(parseFloat(r.amount || 0)), cap(r.frequency)''')
sub('''cells:["Total", "", "", sumPaid(shown).toFixed(2),''', '''cells:["Total", "", "", gbp0(sumPaid(shown)),''')
sub('''cells:[escHtml(r.donor), parseFloat(r.amount || 0).toFixed(2), cap(r.frequency)''', '''cells:[escHtml(r.donor), gbp0(parseFloat(r.amount || 0)), cap(r.frequency)''')
sub('''cells:["Total", sumPaid(rs).toFixed(2),''', '''cells:["Total", gbp0(sumPaid(rs)),''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
# amounts now carry their own £: headings say "Paid"
s = open(p, encoding="utf-8").read()
assert s.count('["Paid £",') == 2 and s.count('>Paid £</th>') == 2
s = s.replace('["Paid £",', '["Paid",').replace('>Paid £</th>', '>Paid</th>')
open(p, "w", encoding="utf-8").write(s)
