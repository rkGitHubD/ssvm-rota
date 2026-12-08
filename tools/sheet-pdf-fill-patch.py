# Rota Report PDF / print: fonts grow (one scale --k for every font size) until the report fills the A4 page,
# and the sections spread down to the bottom. Longer reports still shrink to one page as before.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''async function rotaSheetPdf(sheet, opts) {''', '''// Grow the report's fonts to fill one A4 page (max px tall), then spread the sections to the bottom
const RS_FIT = "function rsFit(d,max){var p=d.querySelector('.page');if(!p)return 1;var r=d.documentElement;"
  + "p.style.display='flex';p.style.flexDirection='column';p.style.justifyContent='space-between';"
  + "r.style.setProperty('--k','1');if(p.scrollHeight>max)return 1;var lo=1,hi=1.9;"
  + "for(var i=0;i<10;i++){var m=(lo+hi)/2;r.style.setProperty('--k',String(m));if(p.scrollHeight<=max)lo=m;else hi=m;}"
  + "r.style.setProperty('--k',String(lo));p.style.justifyContent='flex-start';"
  + "if(max-p.scrollHeight<=60){p.style.justifyContent='space-between';p.style.minHeight=max+'px';}return lo;}";   // spread only a small leftover
async function rotaSheetPdf(sheet, opts) {''')
sub('''    await new Promise(r => setTimeout(r, 400));
    const canvas = await window.html2canvas(doc.querySelector(".page") || doc.body, { scale: 2, backgroundColor: "#ffffff" });''',
'''    await new Promise(r => setTimeout(r, 400));
    frame.contentWindow.eval(RS_FIT + ";rsFit(document,1046);");
    await new Promise(r => setTimeout(r, 50));
    const canvas = await window.html2canvas(doc.querySelector(".page") || doc.body, { scale: 2, backgroundColor: "#ffffff" });''')
sub('''  h += "</div>";
  if (htmlOnly) return h + "</body></html>";''', '''  h += "</div>";
  h = h.replace(/font-size:(\\d+(?:\\.\\d+)?)px/g, "font-size:calc($1px * var(--k,1))");   // one scale for every font
  if (htmlOnly) return h + "</body></html>";''')
sub('''    + "<script>window.onload=function(){var h=document.body.scrollHeight,max=1040;if(h>max)document.body.style.zoom=(max/h).toFixed(3);setTimeout(function(){window.print();},300);};<\\/script>"''',
    '''    + "<script>" + RS_FIT + ";window.onload=function(){if(rsFit(document,1036)===1){var h=document.body.scrollHeight,max=1040;if(h>max)document.body.style.zoom=(max/h).toFixed(3);}setTimeout(function(){window.print();},300);};<\\/script>"''')
open(p, "w").write(s); print("ok")
