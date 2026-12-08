# Rota Report print: no browser header/footer (file name, date/time, web address). With a zero page
# margin the browser has nowhere to put them; the 10mm margin moves onto the page itself.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''    + "@page{size:A4;margin:10mm}*{box-sizing:border-box;margin:0;padding:0}"''',
    '''    + "@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}@media print{body{padding:10mm}}"''')
open(p, "w").write(s); print("ok")
