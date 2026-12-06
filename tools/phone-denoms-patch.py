# Phone Rota Sheet: denomination counts were overwritten by the old values (spread order); fix,
# and use the number keypad.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''<input type="number" min="0" value={cnt} onChange={function(e){up({denoms:{...s.denoms,[d.label]:{...(s.denoms&&s.denoms[d.label]),count:e.target.value},...s.denoms}});}}''',
'''<input type="number" min="0" inputMode="numeric" pattern="[0-9]*" value={cnt} onChange={function(e){var c=e.target.value; up({denoms:{...(s.denoms||{}),[d.label]:{...((s.denoms||{})[d.label]||{}),count:c,amount:((parseFloat(c)||0)*d.val).toFixed(2)}}});}}''')
open(p, "w").write(s)
print("ok")
