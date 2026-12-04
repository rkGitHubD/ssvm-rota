# "9 weeks of Rota in the next 3 months aren't confirmed yet"
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
a = '''one:"week in the next 3 months isn't confirmed yet", many:"weeks in the next 3 months aren't confirmed yet"'''
b = '''one:"week of Rota in the next 3 months isn't confirmed yet", many:"weeks of Rota in the next 3 months aren't confirmed yet"'''
for f, strict in [(p, True), (os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.jsx"), False)]:
    t = open(f, encoding="utf-8").read()
    assert t.count(a) == 1 or not strict, f
    open(f, "w", encoding="utf-8").write(t.replace(a, b))
print("patched", p)
