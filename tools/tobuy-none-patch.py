# To buy for temple: a sheet saying "None"/"nil"/"-" counts as empty; nothing to buy shows "Regular pooja items"
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)
sub('''        const buyList = (((lastSheet || {}).toBuy) || "").split(/\\n+/).map(x => x.trim()).filter(Boolean);''',
    '''        const buyList = (((lastSheet || {}).toBuy) || "").split(/\\n+/).map(x => x.trim().replace(/[.]+$/, ""))
          .filter(x => x && !/^(none|nil|nothing|no|n\\/?a|-+|—)$/i.test(x));''')
sub('''          : buyList.join(", ") || "None";''', '''          : buyList.join(", ") || "Regular pooja items";''')
sub('''["🛒", "To buy for temple", "To buy for temple", toBuy === "None" ? <span className="text-slate-400">None</span> :''',
    '''["🛒", "To buy for temple", "To buy for temple", toBuy === "Regular pooja items" ? <span className="text-slate-500">{toBuy}</span> :''')
open(p, 'w').write(s)
