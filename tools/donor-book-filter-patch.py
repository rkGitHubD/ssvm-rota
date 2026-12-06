# Donors and Sankalpam details: list only donors who are sponsoring (a date from today on)
# and have Sankalpam details; "Show all donors" when needed.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''  const uses = name => sponsorships.reduce((t, a) => t + (a.donations || []).filter(d => donorKeyOf(d.donor) === donorKeyOf(name)).length, 0);
  const rows = donors.filter(d => !q ||''',
'''  const uses = name => sponsorships.reduce((t, a) => t + (a.donations || []).filter(d => donorKeyOf(d.donor) === donorKeyOf(name)).length, 0);
  const [all, setAll] = useState(false);
  const todayD = localDay(new Date());
  const sponsoring = new Set(sponsorships.flatMap(a => (a.donations || []).filter(d => (d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).some(x => x >= todayD)).map(d => donorKeyOf(d.donor))));
  const hasSk = d => !!(d.gothram || d.nakshatram || cleanFamily(d.family).length);
  const mainList = donors.filter(d => sponsoring.has(donorKeyOf(d.name)) && hasSk(d));
  const rows = (all ? donors : mainList).filter(d => !q ||''')
sub('''          <span className="block text-xs text-slate-500">{donors.length} donors · {withSk} with Sankalpam details — used on the dashboard, WhatsApp message and Rota Sheet</span>''',
'''          <span className="block text-xs text-slate-500">{mainList.length} sponsoring with Sankalpam details — used on the dashboard, WhatsApp message and Rota Sheet</span>''')
sub('''          {!form && <button onClick={() => setForm({ name: "", family: [] })}''',
'''          <button onClick={() => setAll(!all)} className="text-xs font-semibold text-indigo-600 px-1">{all ? "Only sponsoring with details" : "Show all donors (" + donors.length + ")"}</button>
          {!form && <button onClick={() => setForm({ name: "", family: [] })}''')
sub('''<p className="text-sm text-slate-400 text-center py-3">No donors{q ? " match" : " yet"}.</p>''',
'''<p className="text-sm text-slate-400 text-center py-3">{q ? "No donors match." : all ? "No donors yet." : "No current sponsors with Sankalpam details yet."}</p>''')
sub("""  const withSk = donors.filter(d => d.gothram || d.nakshatram || cleanFamily(d.family).length).length;
""", "")
open(p, "w").write(s)
print("ok")
