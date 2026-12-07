# Budget form: no "Other (not a sponsorable item)" dropdowns. A line that is an item (or a new, empty line)
# has the item dropdown; a line with its own name (e.g. Electricity) shows just that name.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''Item{items.length > 0 && (() => { const mi = itemOfLine(l);
                  return <select value={mi ? mi.id : l.label || l.other ? "__other" : ""}''',
    '''Item{items.length > 0 && (() => { const mi = itemOfLine(l);
                  if (!mi && (l.label || l.other)) return null;
                  return <select value={mi ? mi.id : ""}''')
sub('''
                    <option value="__other">Other (not a sponsorable item)…</option></select>; })()}''', '''</select>; })()}''')
sub('col-span-12 sm:col-span-4"}>Item{items.length > 0', 'col-span-12 sm:col-span-4"}>{items.length > 0')
open(p, "w").write(s)
print("ok")
