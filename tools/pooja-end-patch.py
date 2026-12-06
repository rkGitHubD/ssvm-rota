# A pooja's closing time: the usual end (usual start + duration), not its own start + duration,
# unless it starts at or after the usual end.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''function invFill(row, itineraries, config, st) {''',
'''// Closing time: as usual (usual start + duration) when the pooja overlaps the usual time;
// its own start + duration if it is over before the usual start or starts after the usual end
const pad5 = t => { const m = /^(\\d{1,2})[:.](\\d{2})/.exec(t || ""); return m ? m[1].padStart(2, "0") + ":" + m[2] : ""; };
const poojaEnd = (start, config) => { const usual = addHours(config.startTime, config.duration);
  const own = addHours(start, config.duration), us = pad5(config.startTime);
  if (!usual || !pad5(start) || (us && own < us)) return own;      // a separate (e.g. morning) pooja: its own hours
  return pad5(start) < usual ? usual : own; };
function invFill(row, itineraries, config, st) {''')
sub('''  const start = (it && it.time) || "", end = start ? addHours(start, config.duration) : "";''',
'''  const start = (it && it.time) || "", end = start ? poojaEnd(start, config) : "";''')
sub('''        const endT = addHours(startT, config.duration);''', '''        const endT = poojaEnd(startT, config);''')
open(p, "w").write(s)
print("ok")
