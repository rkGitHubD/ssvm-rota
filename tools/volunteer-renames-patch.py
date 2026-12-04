# Volunteer menu: "Event Schedule" → "Temple Schedule" (Master Data keeps
# "Event Schedule" for the editor); "Ask to swap a week" → "Request for Swap";
# "Let the team know you are available" → "Let SSVM committee know you are
# available for General Help".
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)
sub('''["Event Schedule","Services","Book Pooja","My Requests"]''', '''["Temple Schedule","Services","Book Pooja","My Requests"]''')
sub('''setSubTab(approved ? "Event Schedule" : "My Requests");''', '''setSubTab(approved ? "Temple Schedule" : "My Requests");''')
sub('''"Event Schedule":"🕉️",''', '''"Temple Schedule":"🕉️",''')
sub('''you will be able to see Services and Event Schedule.''', '''you will be able to see Services and Temple Schedule.''')
sub('''{subTab==="Event Schedule" && <VolunteerItinerary''', '''{subTab==="Temple Schedule" && <VolunteerItinerary''')
sub('''// ─── Volunteer: Event Schedule (read-only''', '''// ─── Volunteer: Temple Schedule (read-only''')
sub('''"Members see the closure on the Event Schedule once published.''', '''"Members see the closure on the Temple Schedule once published.''')
sub('''Event Schedule screen until the day has passed.''', '''Temple Schedule screen until the day has passed.''')
sub('''Let the team know you are available''', '''Let SSVM committee know you are available for General Help''', 2)
sub('''Ask to swap a week''', '''Request for Swap''', 2)
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
