# Rota Report PDF, Income table: how many in each payment type, e.g. "1× £3.00" under Cash.
# Archana: each type's amount ÷ ticket price; donations and expenses: entries by payment type.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''  const regRow = (name, r, n) => "<tr><td><b>" + name + "</b></td><td>" + range(r, n) + "</td><td class='n'>" + (parseInt(n) || 0) + "</td><td class='n'>" + gbp(r.cashAmount) + "</td><td class='n'>" + gbp(r.sumupAmount) + "</td><td class='n'>" + gbp(r.onlineAmount) + "</td><td class='n'><b>" + gbp(r.amount) + "</b></td></tr>";''',
'''  // "3× £9.00" — how many paid that way, then the amount
  const qty = (q, v) => (q > 0 ? "<span class='q'>" + q + "×</span> " : "") + gbp(v);
  const regRow = (name, r, n, q) => { q = q || {};
    return "<tr><td><b>" + name + "</b></td><td>" + range(r, n) + "</td><td class='n'>" + (parseInt(n) || 0) + "</td><td class='n'>" + qty(q.cash, r.cashAmount) + "</td><td class='n'>" + qty(q.sumup, r.sumupAmount) + "</td><td class='n'>" + qty(q.online, r.onlineAmount) + "</td><td class='n'><b>" + gbp(r.amount) + "</b></td></tr>"; };
  const archPrice = at.dayType === "special" ? 5 : 3;
  const archQ = { cash: Math.round(parseFloat(at.cashAmount || 0) / archPrice), sumup: Math.round(parseFloat(at.sumupAmount || 0) / archPrice), online: Math.round(parseFloat(at.onlineAmount || 0) / archPrice) };
  const byPay = list => ({ cash: list.filter(d => (d.pay || "cash") === "cash").length, sumup: list.filter(d => d.pay === "sumup").length, online: list.filter(d => d.pay === "online").length });''')
sub('''    + regRow("Archana" + (at.dayType === "special" ? " (£5)" : " (£3)"), at, at.ticketCount)
    + regRow("Donations", db, db.count)''',
'''    + regRow("Archana" + (at.dayType === "special" ? " (£5)" : " (£3)"), at, at.ticketCount, archQ)
    + regRow("Donations", db, db.count, byPay(db.donors || []))''')
sub('''    + regRow("Expenses (out)", ev, ev.count)''', '''    + regRow("Expenses (out)", ev, ev.count, byPay(ev.payees || []))''')
sub('''    + ".tx{white-space:pre-wrap;''', '''    + ".q{color:#64748b;font-weight:normal;margin-right:2px}"
    + ".tx{white-space:pre-wrap;''')
open(p, "w").write(s)
print("ok")
