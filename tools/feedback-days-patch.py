# Feedback day list: the last 4 finished rota Sundays, plus any finished
# special occasion from the last 4 months (closed days left out).
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
a = '''// Finished rota days (Sundays and special occasions) of the last 120 days, newest first, closed days left out
function feedbackDays(specials, itineraries) {
  const today = localDay(new Date());
  const from = new Date(); from.setDate(from.getDate() - 120); const fromDay = localDay(from);
  const y = new Date().getFullYear();
  return rotaDayRows(y - 1, y, specials).filter(r => r.day < today && r.day >= fromDay && !closedOn(itineraries, r.day)).reverse()
    .map(r => ({ day: r.day, occasion: r.occasions.join(" & "), label: fbDayLabel(r.day, r.occasions.join(" & ")) }));
}'''
b = '''// Feedback days, newest first: the last 4 finished rota Sundays, plus finished
// special occasions of the last 4 months (closed days left out)
function feedbackDays(specials, itineraries) {
  const today = localDay(new Date());
  const from = new Date(); from.setDate(from.getDate() - 120); const fromDay = localDay(from);
  const y = new Date().getFullYear();
  const rows = rotaDayRows(y - 1, y, specials).filter(r => r.day < today && r.day >= fromDay && !closedOn(itineraries, r.day)).reverse();
  const sundays = rows.filter(r => new Date(r.day + "T12:00:00").getDay() === 0).slice(0, 4).map(r => r.day);
  return rows.filter(r => sundays.includes(r.day) || r.occasions.length)
    .map(r => ({ day: r.day, occasion: r.occasions.join(" & "), label: fbDayLabel(r.day, r.occasions.join(" & ")) }));
}'''
for f in [p, os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.jsx")]:
    t = open(f, encoding="utf-8").read(); assert t.count(a) == 1, f
    open(f, "w", encoding="utf-8").write(t.replace(a, b))
print("patched", p)
