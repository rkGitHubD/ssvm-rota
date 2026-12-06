# Rota Report PDF: stop phone browsers enlarging long text (volunteers, sponsors) so every box
# uses the same font; one style for free-text boxes; file name "SSVM Rota Report dd-mm-yy.pdf".
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''const sheetWaText = (sh, config) =>''', '''// "SSVM Rota Report 06-12-26" (a file name can't contain "/")
const reportName = (sh, config) => { const d = String((sh || {}).date || "").slice(0, 10).split("-");
  return ((config || {}).orgName || "SSVM") + " Rota Report" + (d.length === 3 ? " " + d[2] + "-" + d[1] + "-" + d[0].slice(2) : ""); };
const sheetWaText = (sh, config) =>''')
sub('''    return new File([pdf.output("blob")], "Rota Report " + (sheet.date || "") + ".pdf", { type: "application/pdf" });''',
'''    return new File([pdf.output("blob")], reportName(sheet, opts && opts.config) + ".pdf", { type: "application/pdf" });''')
sub('''  let h = "<!DOCTYPE html><html><head><meta charset='utf-8'/><title>Rota Report " + esc(s.date) + "</title><style>"''',
'''  let h = "<!DOCTYPE html><html><head><meta charset='utf-8'/><meta name='viewport' content='width=760'/><title>" + esc(reportName(s, config)) + "</title><style>"
    + "html{-webkit-text-size-adjust:100%;-moz-text-size-adjust:100%;text-size-adjust:100%}"''')
sub('''    + ".ok{color:#166534}.bad{color:#b91c1c}@media print{.noprint{display:none!important}}"''',
'''    + ".tx{white-space:pre-wrap;font-size:10px;font-weight:normal;line-height:1.4}"
    + ".ok{color:#166534}.bad{color:#b91c1c}@media print{.noprint{display:none!important}}"''')
sub('''  if (sponsors.length) h += "<div class='box' style='margin-bottom:6px'><div class='l'>Sponsors</div><div>" + sponsors.join(", ") + "</div></div>";''',
'''  if (sponsors.length) h += "<div class='box' style='margin-bottom:6px'><div class='l'>Sponsors</div><div class='tx'>" + sponsors.join(", ") + "</div></div>";''')
sub('''<div class='l'>Volunteers</div><div style='white-space:pre-wrap;font-size:10px'>" + dash(s.volunteers) + "</div></div>"''',
'''<div class='l'>Volunteers</div><div class='tx'>" + dash(s.volunteers) + "</div></div>"''')
sub('''"<div class='box'><div class='l'>" + l + "</div><div style='white-space:pre-wrap'>" + dash(v) + "</div></div>").join("") + "</div>";''',
'''"<div class='box'><div class='l'>" + l + "</div><div class='tx'>" + dash(v) + "</div></div>").join("") + "</div>";''')
sub('''    ? linked.map(d => esc(d.donor) + " <i>(" + esc(d.area) + ")</i>")''', '''    ? linked.map(d => esc(d.donor) + " (" + esc(d.area) + ")")''')
open(p, "w").write(s)
print("ok")
