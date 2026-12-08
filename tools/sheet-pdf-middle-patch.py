# Rota Report PDF: middle font size (grow at most 18%), small leftover spread; signature box smaller with
# Head count next to it (moved from the Closing balance box).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''if(p.scrollHeight>max)return 1;var lo=1,hi=1.9;''', '''if(p.scrollHeight>max)return 1;var lo=1,hi=1.18;''')
sub('''"if(max-p.scrollHeight<=60){''', '''"if(max-p.scrollHeight<=170){''')
sub('''<div class='l' style='margin-top:8px'>Head count</div><div class='v' style='font-size:12.5px'>" + dash(s.headcount || s.headCount) + "</div></div></div>";''',
    '''</div></div>";''')
sub('''  h += "<div class='grid' style='grid-template-columns:2fr 1fr'><div class='box'><div class='l'>Rota Lead signature — " + dash(s.rotaLead) + "</div><div style='height:40px'>" + sig + "</div></div>"''',
    '''  h += "<div class='grid' style='grid-template-columns:1.6fr 1fr 1fr'><div class='box'><div class='l'>Rota Lead signature — " + dash(s.rotaLead) + "</div><div style='height:28px;overflow:hidden'>" + sig + "</div></div>"
    + "<div class='box'><div class='l'>Head count</div><div class='v' style='font-size:12.5px'>" + dash(s.headcount || s.headCount) + "</div></div>"''')
sub('''  const sig = s.signature ? "<img src='" + s.signature + "' style='height:34px'/>"''', '''  const sig = s.signature ? "<img src='" + s.signature + "' style='height:28px'/>"''')
open(p, "w").write(s); print("ok")
