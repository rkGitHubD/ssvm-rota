# Rota Sheet (screen and PDF): sponsors' names only, no Sankalpam details.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''                                {sankalpamText(sp) && <span className="block text-[11px] text-amber-700 font-normal">🙏 {sankalpamText(sp)}</span>}
''', '')
sub('''    ? linked.map(d => esc(d.donor) + " <i>(" + esc(d.area) + ")</i>" + (sankalpamText(d) ? " — " + esc(sankalpamText(d)) : ""))''',
'''    ? linked.map(d => esc(d.donor) + " <i>(" + esc(d.area) + ")</i>")''')
open(p, "w").write(s)
print("ok")
