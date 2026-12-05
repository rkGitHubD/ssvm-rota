# Temple Admin → 🖼 Posters: the thank-you poster (component in tools/poster.jsx).
# App data "rota-poster" (admin-only save). Pictures: docs/poster/deity.jpg, qr.png.
import sys, os
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)
comp = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "poster.jsx"), encoding="utf-8").read()
sub('''// ─── Supabase DB helper ''', comp + '''// ─── Supabase DB helper ''')
sub('''  const [donors,        setDonors]        = useState([]);''', '''  const [donors,        setDonors]        = useState([]);
  const [poster,        setPoster]        = useState({});''')
sub('''  const upDonors       = v => { setDonors(v);       DB.set("rota-donors",       v); };''', '''  const upDonors       = v => { setDonors(v);       DB.set("rota-donors",       v); };
  const upPoster       = v => { setPoster(v);       DB.set("rota-poster",       v); };''')
sub('''    setDonors(LS.get("rota-donors", []));''', '''    setDonors(LS.get("rota-donors", []));
    setPoster(LS.get("rota-poster", {}));''')
sub('''        setDonors(g("rota-donors", []));''', '''        setDonors(g("rota-donors", []));
        setPoster(g("rota-poster", {}));''')
sub('''"rota-donors":setDonors };''', '''"rota-donors":setDonors, "rota-poster":setPoster };''')
sub('''prasadham,priests,hundi,budgets,fbQuestions,donors}}/>}''', '''prasadham,priests,hundi,budgets,fbQuestions,donors,poster}}/>}''')
sub('''    "rota-donors":       allData.donors,''', '''    "rota-donors":       allData.donors,
    "rota-poster":       allData.poster,''')
a = s.index('{subTab==="Master Data"  && <MasterData '); b = s.index("/>}", a)
s = s[:a] + s[a:b] + " poster={poster} upPoster={upPoster}" + s[b:]
sub('''fbQuestions, upFbQuestions, donors=[], upDonors })''', '''fbQuestions, upFbQuestions, donors=[], upDonors, poster={}, upPoster })''')
sub('''keys:["bookings","finance","services","sponsorships","inventory","itinerary","prasadham","priests","feedback"] },''',
    '''keys:["bookings","finance","services","sponsorships","posters","inventory","itinerary","prasadham","priests","feedback"] },''')
sub('''  { key:"feedback",     label:"⭐ Feedback",        desc:"Questions & scores" },''', '''  { key:"feedback",     label:"⭐ Feedback",        desc:"Questions & scores" },
  { key:"posters",      label:"🖼 Posters",         desc:"Thank-you poster" },''')
sub('''      {section==="feedback"     && <MDFeedback''', '''      {section==="posters"      && <MDPosters poster={poster} upPoster={upPoster} config={config} specials={specials} sponsorships={sponsorships} rotaSheets={rotaSheets} rotas={rotas} prasadham={prasadham} itineraries={itineraries} showToast={showToast}/>}
      {section==="feedback"     && <MDFeedback''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
