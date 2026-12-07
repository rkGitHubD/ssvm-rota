# Items always listed in alphabetical order: sponsoring dropdown, item filter, items list, budget table.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''  const choices = items.filter(a => !a.serviceId || (initial.itemKey === "a:" + a.id));''',
    '''  const choices = items.filter(a => !a.serviceId || (initial.itemKey === "a:" + a.id)).sort(byName);''')
sub('''          {items.filter(a => !a.serviceId).map(a => (''', '''          {items.filter(a => !a.serviceId).sort(byName).map(a => (''')
sub('''<option value="">All items</option>{items.map(a =>''', '''<option value="">All items</option>{items.slice().sort(byName).map(a =>''')
sub('''note={items.filter(a => !a.serviceId).length ? items.filter(a => !a.serviceId).map(a=>a.name)''', '''note={items.filter(a => !a.serviceId).length ? items.filter(a => !a.serviceId).sort(byName).map(a=>a.name)''')
sub('''            {lines.map(l => { const k = lineKind(l), c = lineCost(l)''', '''            {lines.slice().sort((x, y) => lineName(x).localeCompare(lineName(y))).map(l => { const k = lineKind(l), c = lineCost(l)''')
sub('''function SponsorshipForm(''', '''const byName = (a, b) => String(a.name || "").localeCompare(String(b.name || ""), "en", { sensitivity: "base" });
function SponsorshipForm(''')
open(p, "w").write(s)
print("ok")
