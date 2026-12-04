# Admin Dashboard redesign: the period calendar (a duplicate of Rota Calendar)
# goes; the Next Rota card stays; new sections from tools/dashboard.jsx:
# Needs attention, Finance, Rota & people, Temple, Unfilled (next 3 months).
# Tiles open Master Data at the right section through MD_START.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
new = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), encoding="utf-8").read()

def sub(old, rep):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, rep)

i = s.index("function Dashboard({")
j = s.index("// ─── Month Calendar Grid")
old = s[i:j]
a = old.index("      {/* ── 1. NEXT ROTA ── */}")
b = old.index("      {/* ── 2. CALENDAR ── */}")
next_rota = old[a:b].rstrip() + "\n"
click = 'onClick={()=>{setSelectedSlot(next); setTab("Rota Calendar");}}'
assert next_rota.count(click) == 1
next_rota = next_rota.replace(click, 'onClick={()=>setTab("Rota Calendar")}')
assert "/*NEXT_ROTA*/" in new
s = s[:i] + new.replace("/*NEXT_ROTA*/\n", next_rota) + "\n" + s[j:]

# App passes the extra data
sub('{subTab==="Dashboard"    && <Dashboard ',
    '{subTab==="Dashboard"    && <Dashboard generalOffers={generalOffers} hundi={hundi} budgets={budgets} cashInHand={cashInHand} ')

# Master Data opens at the section a dashboard tile asked for
sub('''  const [section, setSection] = useState("members");
  return (''', '''  const [section, setSection] = useState(() => { const s0 = MD_START.section || "members"; MD_START.section = null; return s0; });
  return (''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)
