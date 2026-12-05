# Master Data → Assignments: remove the old week list + per-week editor left below
# Special Occasions (weeks are assigned from the Rota Calendar and the generator).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
a = s.index('''    <SpecialOccasions specials={specials} upSpecials={upSpecials} showToast={showToast}/>
    <div className="flex flex-col md:flex-row gap-5 md:items-start">''')
a = s.index("\n", a) + 1
end_marker = '''              <button onClick={save} className="bg-indigo-600 text-white px-8 py-2.5 rounded-xl font-bold hover:bg-indigo-700 shadow-sm">Save Assignme'''
e = s.index(end_marker, a)
tail = '''            </div>
          </div>
        )}
      </div>
    </div>
'''
e = s.index(tail, e) + len(tail)
assert s[e:e+30].startswith("    </div>\n  );\n}"), s[e:e+40]
s = s[:a] + s[e:]
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
