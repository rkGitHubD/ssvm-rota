# Several feedback forms: standard (every rota day) and special occasion (linked
# days). Replaces the feedback components with tools/feedback.jsx and updates
# the dashboard tile and Master Data wiring. Server: supabase/feedback-forms.sql.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)
a = s.index("// ─── Feedback ──"); b = s.index("// ─── Supabase DB helper")
s = s[:a] + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.jsx"), encoding="utf-8").read() + "\n" + s[b:]
sub('''<MDFeedback fb={fbQuestions} upFb={upFbQuestions} showToast={showToast}/>''', '''<MDFeedback fb={fbQuestions} upFb={upFbQuestions} showToast={showToast} specials={specials}/>''')
sub('''          {(fbItems || (fbQuestions && fbQuestions.published)) && (() => { const st = feedbackStats(fbItems || [], (fbQuestions && fbQuestions.questions) || []);''',
    '''          {(fbItems || fbForms(fbQuestions).some(f => f.published)) && (() => { const fbF = fbForms(fbQuestions); const st = feedbackStats(fbItems || [], fbF.flatMap(f => f.questions || []));''')
sub('''sub={st.count ? nOf(st.count, "response", "responses") + " · " + nOf(st.list.length, "question", "questions") : (fbQuestions && fbQuestions.published ? "Published · no responses yet" : "No responses yet")}/>; })()}''',
    '''sub={st.count ? nOf(st.count, "response", "responses") + " · " + nOf(fbF.filter(f => f.published).length, "form open", "forms open") : (fbF.some(f => f.published) ? "Published · no responses yet" : "No responses yet")}/>; })()}''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
