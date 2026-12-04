# Needs attention, titled "next 3 months"; lines no longer repeat it:
#   28 days to our next special pooja "New Year"
#   9 weeks of Rota aren't confirmed yet
#   14 rota weeks without a sponsor
#   8 out of 8 weeks without Prasadham confirmation
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
R = [
('''one:"week of Rota in the next 3 months isn't confirmed yet", many:"weeks of Rota in the next 3 months aren't confirmed yet"''',
 '''one:"week of Rota isn't confirmed yet", many:"weeks of Rota aren't confirmed yet"'''),
('''one:"rota day without a sponsor in the next 3 months", many:"rota days without a sponsor in the next 3 months"''',
 '''one:"rota week without a sponsor", many:"rota weeks without a sponsor"'''),
('''one:"of the next 8 rota days has no prasadham", many:"of the next 8 rota days have no prasadham"''',
 '''one:"out of " + next8.length + " weeks without Prasadham confirmation", many:"out of " + next8.length + " weeks without Prasadham confirmation"'''),
('''<DashSection title="Needs attention">''', '''<DashSection title="Needs attention · next 3 months">'''),
('''                <b className="text-violet-800">{nextOccasion.days === 0 ? "Today" : nextOccasion.days === 1 ? "Tomorrow" : nextOccasion.days + " days"}</b>
                {nextOccasion.days > 1 ? " to " : ": "}<b className="text-slate-900">{nextOccasion.names.join(" & ")}</b>''',
 '''                {nextOccasion.days > 1
                  ? <><b className="text-violet-800 tabular-nums">{nextOccasion.days} days</b> to our next special pooja </>
                  : <>Our next special pooja is <b className="text-violet-800">{nextOccasion.days === 0 ? "today" : "tomorrow"}</b>: </>}
                <b className="text-slate-900">“{nextOccasion.names.join(" & ")}”</b>'''),
]
for f, strict in [(p, True), (os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), False)]:
    t = open(f, encoding="utf-8").read()
    for a, b in R:
        assert t.count(a) == 1 or not strict, (f, a[:60])
        t = t.replace(a, b)
    open(f, "w", encoding="utf-8").write(t)
print("patched", p)
