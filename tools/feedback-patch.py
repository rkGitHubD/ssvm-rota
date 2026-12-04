# Feedback: Volunteer tab "Feedback" (members give 1–5 stars per question for a
# finished rota day, named or anonymous, optional notes); Master Data → Temple
# Admin → "⭐ Feedback" (questions add/edit/delete/reorder, Publish, results);
# Dashboard tile with the overall score. Components: tools/feedback.jsx.
# Server: supabase/feedback.sql.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)

comp = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.jsx"), encoding="utf-8").read()
sub('''// ─── Supabase DB helper ''', comp + '''
// ─── Supabase DB helper ''')

# App state + saving + loading + sync + backup
sub('''  const [itineraries,   setItineraries]   = useState([]);''', '''  const [itineraries,   setItineraries]   = useState([]);
  const [fbQuestions,   setFbQuestions]   = useState(FB_BLANK);''')
sub('''  const upItineraries  = v => { setItineraries(v);  DB.set("rota-itineraries",  v); };''',
    '''  const upItineraries  = v => { setItineraries(v);  DB.set("rota-itineraries",  v); };
  const upFbQuestions  = v => { setFbQuestions(v);  DB.set("rota-fbquestions",  v); };''')
sub('''    setPriests(storedPriests);''', '''    setPriests(storedPriests);
    setFbQuestions(LS.get("rota-fbquestions", FB_BLANK));''')
sub('''        setPriests(g("rota-priests", []));''', '''        setPriests(g("rota-priests", []));
        setFbQuestions(g("rota-fbquestions", FB_BLANK));''')
sub('''"rota-budgets":setBudgets, "rota-priests":setPriests };''', '''"rota-budgets":setBudgets, "rota-priests":setPriests, "rota-fbquestions":setFbQuestions };''')
sub('''prasadham,priests,hundi,budgets}}/>}''', '''prasadham,priests,hundi,budgets,fbQuestions}}/>}''')
sub('''    "rota-priests":      allData.priests,
  };''', '''    "rota-priests":      allData.priests,
    "rota-fbquestions":  allData.fbQuestions,
  };''')

# Volunteer tab
sub('''    ? ["Temple Schedule","Services","Book Pooja","My Requests"]''', '''    ? ["Temple Schedule","Services","Book Pooja","My Requests","Feedback"]''')
sub('''"Temple Schedule":"🕉️",''', '''"Temple Schedule":"🕉️","Feedback":"⭐",''')
sub('''        {subTab==="Temple Schedule" && <VolunteerItinerary itineraries={itineraries}/>}''',
    '''        {subTab==="Temple Schedule" && <VolunteerItinerary itineraries={itineraries}/>}
        {subTab==="Feedback"        && <VolunteerFeedback fb={fbQuestions} specials={specials} itineraries={itineraries} showToast={showToast}/>}''')

# Master Data section (Temple Admin)
sub('''keys:["bookings","finance","services","sponsorships","inventory","itinerary","prasadham","priests"] },''',
    '''keys:["bookings","finance","services","sponsorships","inventory","itinerary","prasadham","priests","feedback"] },''')
sub('''  { key:"bookings",     label:"🪔 Pooja Bookings",  desc:"Requests from devotees" },
];''', '''  { key:"bookings",     label:"🪔 Pooja Bookings",  desc:"Requests from devotees" },
  { key:"feedback",     label:"⭐ Feedback",        desc:"Questions & scores" },
];''')
sub('''upPriests, hundi=[], upHundi, budgets=[], upBudgets })''', '''upPriests, hundi=[], upHundi, budgets=[], upBudgets, fbQuestions, upFbQuestions })''')
sub('''      {section==="itinerary"    && ''', '''      {section==="feedback"     && <MDFeedback fb={fbQuestions} upFb={upFbQuestions} showToast={showToast}/>}
      {section==="itinerary"    && ''')
a = s.index('{subTab==="Master Data"  && <MasterData ')
b = s.index("/>}", a)
s = s[:a] + s[a:b] + " fbQuestions={fbQuestions} upFbQuestions={upFbQuestions}" + s[b:]

# Dashboard tile
sub('''                     generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[] }) {''',
    '''                     generalOffers=[], hundi=[], budgets=[], cashInHand={}, itineraries=[], fbQuestions=FB_BLANK }) {
  // Feedback scores (admins; from the server)
  const [fbItems, setFbItems] = useState(null);
  useEffect(() => {
    if (!isConfigured() || !DB.token) return;
    DB.rpc("rota_feedback_list", { p_token: DB.token }).then(r => { if (r && r.items) setFbItems(r.items); }).catch(() => {});
  }, []);''')
sub('''            bar={next8.length ? nextPrasadham / next8.length : 0} onClick={()=>openMD("prasadham")} sub="next rota days"/>
        </div>''', '''            bar={next8.length ? nextPrasadham / next8.length : 0} onClick={()=>openMD("prasadham")} sub="next rota days"/>
          {(fbItems || (fbQuestions && fbQuestions.published)) && (() => { const st = feedbackStats(fbItems || [], (fbQuestions && fbQuestions.questions) || []);
            return <Kpi label="Feedback score" value={st.count ? "★ " + st.overall.toFixed(1) + " / 5" : "—"} tone={!st.count ? "slate" : st.overall >= 4 ? "green" : st.overall >= 3 ? "amber" : "red"}
              bar={st.count ? st.overall / 5 : undefined} onClick={()=>openMD("feedback")}
              sub={st.count ? nOf(st.count, "response", "responses") + " · " + nOf(st.list.length, "question", "questions") : (fbQuestions && fbQuestions.published ? "Published · no responses yet" : "No responses yet")}/>; })()}
        </div>''')
a = s.index('{subTab==="Dashboard"    && <Dashboard ')
b = s.index("/>}", a)
s = s[:a] + s[a:b] + " fbQuestions={fbQuestions}" + s[b:]
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
