# To buy for temple: event items tagged with the event's name; "Regular pooja items" when the sheet list is empty
p = 'Index.html'; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:90], s.count(old)); s = s.replace(old, new)
sub('''        const buyList = (((lastSheet || {}).toBuy) || "").split(/\\n+/).map(x => x.trim()).filter(Boolean);
        events.forEach(e => (e.toBuy || "").split(/[\\n,]+/).map(x => x.trim()).filter(Boolean)
          .forEach(x => { if (!buyList.some(y => y.toLowerCase() === x.toLowerCase())) buyList.push(x); }));
        const toBuy = buyList.join(", ") || "None";''',
'''        // The last sheet's list, then each event's extra items tagged with the event (no repeats)
        const buyList = (((lastSheet || {}).toBuy) || "").split(/\\n+/).map(x => x.trim()).filter(Boolean);
        const seen = buyList.map(y => y.toLowerCase()), extras = [];
        events.forEach(e => { const add = (e.toBuy || "").split(/[\\n,]+/).map(x => x.trim())
            .filter(x => x && !seen.includes(x.toLowerCase()) && seen.push(x.toLowerCase()));
          if (add.length) extras.push(add.join(", ") + " (" + e.title + ")"); });
        const toBuy = extras.length ? (buyList.length ? buyList.join(", ") : "Regular pooja items") + ", plus " + extras.join("; ")
          : buyList.join(", ") || "None";''')
open(p, 'w').write(s)
