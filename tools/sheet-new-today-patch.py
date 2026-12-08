# Rota Leads start a Rota Report only on the day of their own rota (lead or secondary that day); dated that day; it opens if already started.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''    const nextSlot = allSlots.find(sl => {
      const ds = toDateStr(sl.date);
      return ds >= todayStr && !closedDates.has(ds);
    });
    const slotDate = nextSlot ? toDateStr(nextSlot.date) : todayStr;''',
'''    const nextSlot = allSlots.find(sl => {
      const ds = toDateStr(sl.date);
      return isAdmin ? ds >= todayStr && !closedDates.has(ds) : ds === todayStr;   // Rota Leads: only the day itself
    });
    const slotDate = isAdmin && nextSlot ? toDateStr(nextSlot.date) : todayStr;''')
sub('''  const openNew = () => {
    const s = blankSheet();''', '''  const openNew = () => {
    if (!isAdmin) {   // a Rota Lead starts a report only on the day of their own rota
      const today = localDay(new Date()), slot = allSlots.find(sl => localDay(sl.date) === today), r = slot ? (rotas[slot.key] || {}) : {};
      const me = currentUser && currentUser.memberId;
      if (!me || !(r.lead === me || (r.secondary || []).includes(me)))
        return showToast(slot ? "You can start a Rota Report only on the day of your own rota — today's rota is someone else's" : "You can start a Rota Report only on the day of your own rota", "error");
      const have = rotaSheets.find(x => String(x.date || "").slice(0, 10) === today);
      if (have) { setEditId(have.id); setView("edit"); return showToast("Today's Rota Report is already started — opened it"); }
    }
    const s = blankSheet();''')
open(p, "w").write(s); print("ok")
