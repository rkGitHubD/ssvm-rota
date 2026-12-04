# Online list: on phones it opens just under the header across the screen
# (12px margins) instead of hanging off the pill and running off the left edge;
# it scrolls when long. Laptops keep the dropdown under the pill.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
old = '''        <div className="absolute right-0 mt-2 w-72 max-w-[calc(100vw-1.5rem)] bg-white text-slate-800 rounded-2xl shadow-xl border border-slate-200 overflow-hidden z-50">'''
new = '''        <div className="fixed left-3 right-3 top-[3.75rem] md:absolute md:left-auto md:right-0 md:top-full md:mt-2 md:w-80 max-h-[75vh] overflow-y-auto bg-white text-slate-800 rounded-2xl shadow-xl border border-slate-200 z-50">'''
assert s.count(old) == 1
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
