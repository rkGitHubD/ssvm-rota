# Next Rota card as its own component: on the admin Dashboard and, read-only, at the top
# of the Rota Lead's Rota Calendar (with both WhatsApp messages).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
a = s.index("      {/* ── 1. NEXT ROTA ── */}\n      {(() => {\n")
b = s.index("      {/* ── Needs attention ── */}")
block = s[a:b]
end = "        );\n      })()}\n\n"
assert block.endswith(end), repr(block[-60:])
body = block[len("      {/* ── 1. NEXT ROTA ── */}\n      {(() => {\n"):-len(end)] + "        );\n"
s = s[:a] + "      {/* ── 1. NEXT ROTA ── */}\n      <NextRotaCard allSlots={allSlots} rotas={rotas} members={members} config={config} setTab={setTab} sponsorships={sponsorships}\n        prasadham={prasadham} priests={priests} rotaSheets={rotaSheets} itineraries={itineraries}/>\n\n" + s[b:]
comp = '''// ─── Next Rota card: admin Dashboard, and read-only on the Rota Lead's calendar ──
function NextRotaCard({ allSlots = [], rotas = {}, members = [], config = {}, setTab = null, sponsorships = [], prasadham = [], priests = [], rotaSheets = [], itineraries = [], readOnly = false }) {
  const today = new Date(); today.setHours(0,0,0,0);
  const getName = id => members.find(m=>m.id===id)?.name||"—";
  const go = () => { if (setTab && !readOnly) setTab("Rota Calendar"); };
''' + body + "}\n\n"
sub("function Dashboard({ allSlots, rotas, members,", comp + "function Dashboard({ allSlots, rotas, members,")
# inside the component: clicks go nowhere when read-only; no admin-only hints
sub('''          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden cursor-pointer hover:border-indigo-200 transition-colors"
            onClick={()=>setTab("Rota Calendar")}>''',
'''          <div className={"bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden " + (readOnly ? "" : "cursor-pointer hover:border-indigo-200 transition-colors")}
            onClick={go}>''')
sub('''                <button onClick={e=>{e.stopPropagation();setTab("Rota Calendar");}} className=''',
'''                {!readOnly && <button onClick={e=>{e.stopPropagation();go();}} className=''')
sub('''font-medium">Calendar →</button>''', '''font-medium">Calendar →</button>}''')
sub('''                {draftIt && (''', '''                {draftIt && !readOnly && (''')
sub('''              <span className="hidden md:inline text-slate-300 text-xl flex-shrink-0">›</span>''',
'''              {!readOnly && <span className="hidden md:inline text-slate-300 text-xl flex-shrink-0">›</span>}''')
# Rota Lead's calendar
sub('''function RotaCalendarWithSettings({ allSlots, rotas, upRotas, members, activities, config, upConfig, specials, upSpecials, showToast, isAdmin, isRotaLead, currentUser, priests, prasadham, itineraries=[] }) {
  return (
    <RotaCalendar''',
'''function RotaCalendarWithSettings({ allSlots, rotas, upRotas, members, activities, config, upConfig, specials, upSpecials, showToast, isAdmin, isRotaLead, currentUser, priests, prasadham, itineraries=[], sponsorships=[], rotaSheets=[] }) {
  return (
    <div className="space-y-3 md:space-y-4">
    {isRotaLead && !isAdmin && <NextRotaCard readOnly allSlots={allSlots} rotas={rotas} members={members} config={config} sponsorships={sponsorships}
      prasadham={prasadham} priests={priests} rotaSheets={rotaSheets} itineraries={itineraries}/>}
    <RotaCalendar''')
sub('''      priests={priests} prasadham={prasadham} itineraries={itineraries}/>
  );
}

// Read-only org info for volunteers''',
'''      priests={priests} prasadham={prasadham} itineraries={itineraries}/>
    </div>
  );
}

// Read-only org info for volunteers''')
sub('''isRotaLead={isRotaLead} currentUser={currentUser} priests={priests} prasadham={prasadham} itineraries={itineraries}/>}
        {subTab==="Requests"''',
'''isRotaLead={isRotaLead} currentUser={currentUser} priests={priests} prasadham={prasadham} itineraries={itineraries} sponsorships={sponsorships} rotaSheets={rotaSheets}/>}
        {subTab==="Requests"''')
open(p, "w").write(s)
print("ok")
