# Rota Sheet PDF (A4): roomier boxes and rows so text sits inside the lines (html2canvas draws
# text a little low), "Income" heading, denomination heading clear of the boxes, volunteers full width.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
a = s.index('''    + "@page{size:A4;margin:10mm}*{box-sizing:border-box;margin:0;padding:0}"''')
b = s.index('''    + "</style></head><body>";''', a)
s = s[:a] + '''    + "@page{size:A4;margin:10mm}*{box-sizing:border-box;margin:0;padding:0}"
    + "body{width:718px;font-family:Arial,Helvetica,sans-serif;font-size:10px;line-height:1.35;color:#1e293b;background:#fff}"
    + ".hd{display:flex;align-items:center;gap:10px;border-bottom:2px solid #3730a3;padding-bottom:8px;margin-bottom:10px}"
    + ".hd img{height:44px;width:44px}.org{font-size:15px;font-weight:900;color:#1e1b4b;line-height:1.3}.sub{font-size:8.5px;color:#64748b;line-height:1.4}"
    + ".badge{margin-left:auto;text-align:right}.badge span{display:inline-block;padding:3px 10px 5px;border-radius:4px;font-weight:bold;font-size:10px;line-height:1.3}"
    + ".grid{display:grid;gap:6px;margin-bottom:8px}.box{border:1px solid #cbd5e1;border-radius:5px;padding:5px 8px 7px;min-width:0;overflow-wrap:anywhere}"
    + ".l{font-size:7.5px;color:#64748b;text-transform:uppercase;letter-spacing:.04em;line-height:1.4;margin-bottom:2px}.v{font-weight:bold;font-size:10.5px;line-height:1.35}"
    + "h2{font-size:11px;color:#3730a3;margin:10px 0 6px;border-bottom:1px solid #c7d2fe;padding-bottom:4px;line-height:1.3}"
    + "table{width:100%;border-collapse:collapse}th{background:#eef2ff;color:#3730a3;font-size:8px;text-align:left;padding:4px 4px 6px;line-height:1.3}"
    + "td{padding:3px 4px 6px;border-bottom:1px solid #e2e8f0;font-size:9.5px;line-height:1.35;vertical-align:top}.n{text-align:right;white-space:nowrap}"
    + "tr.t td{font-weight:bold;background:#f8fafc;border-top:1px solid #cbd5e1}.none{color:#94a3b8;font-style:italic;padding:3px 4px 5px}"
    + ".box table td{border-bottom:0;padding:2px 0 4px}"
    + ".dg{display:grid;grid-template-columns:repeat(10,1fr);gap:4px}.dc{border:1px solid #cbd5e1;border-radius:4px;text-align:center;padding:4px 2px 6px}"
    + ".dc .l{margin-bottom:1px}.dc .sub{font-size:8px}"
    + ".ok{color:#166534}.bad{color:#b91c1c}@media print{.noprint{display:none!important}}"
''' + s[b:]
sub('''  h += "<h2>Money taken</h2><table>''', '''  h += "<h2>Income</h2><table>''')
sub('''  h += "<div class='grid' style='grid-template-columns:1fr 1fr 1fr;margin-top:6px'>"
    + [["Volunteers", s.volunteers], ["To buy", s.toBuy], ["Notes", s.notes]].map(([l, v]) => "<div class='box'><div class='l'>" + l + "</div><div style='white-space:pre-wrap'>" + dash(v) + "</div></div>").join("") + "</div>";''',
'''  h += "<div class='box' style='margin-top:10px;margin-bottom:6px'><div class='l'>Volunteers</div><div style='white-space:pre-wrap;font-size:10px'>" + dash(s.volunteers) + "</div></div>"
    + "<div class='grid' style='grid-template-columns:1fr 1fr'>"
    + [["To buy", s.toBuy], ["Notes", s.notes]].map(([l, v]) => "<div class='box'><div class='l'>" + l + "</div><div style='white-space:pre-wrap'>" + dash(v) + "</div></div>").join("") + "</div>";''')
sub('''<div style='height:36px'>" + sig + "</div></div>"''', '''<div style='height:40px'>" + sig + "</div></div>"''')
sub('''"<div class='box'><div class='l'>Card total</div><div class='v' style='font-size:12px'>"''', '''"<div class='box'><div class='l'>Card total</div><div class='v' style='font-size:12.5px'>"''')
sub('''"</div><div class='l' style='margin-top:4px'>Online total</div><div class='v' style='font-size:12px'>"''', '''"</div><div class='l' style='margin-top:8px'>Online total</div><div class='v' style='font-size:12.5px'>"''')
sub('''"<div class='box'><div class='l'>Closing balance</div><div class='v' style='font-size:12px'>"''', '''"<div class='box'><div class='l'>Closing balance</div><div class='v' style='font-size:12.5px'>"''')
sub('''"</div><div class='l' style='margin-top:4px'>Head count</div><div class='v' style='font-size:12px'>"''', '''"</div><div class='l' style='margin-top:8px'>Head count</div><div class='v' style='font-size:12.5px'>"''')
# the PDF: render at the page width, keep a white margin, fit one A4 page
sub('''  frame.style.cssText = "position:fixed;left:-10000px;top:0;width:800px;height:1200px;border:0";
  document.body.appendChild(frame);
  try {
    const doc = frame.contentDocument;
    doc.open(); doc.write(printRotaSheet(sheet, { ...opts, htmlOnly: true })); doc.close();''',
'''  frame.style.cssText = "position:fixed;left:-10000px;top:0;width:718px;height:1400px;border:0";
  document.body.appendChild(frame);
  try {
    const doc = frame.contentDocument;
    doc.open(); doc.write(printRotaSheet(sheet, { ...opts, htmlOnly: true })); doc.close();
    await Promise.all([...doc.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));''')
for o, n in [('    + "body{width:718px;font-family:Arial', '    + ".page{width:718px;padding:4px 6px 8px}body{font-family:Arial'), ('    + "</style></head><body>";\n\n  // Header', '    + "</style></head><body><div class=\'page\'>";\n\n  // Header'), ('  if (htmlOnly) return h + "</body></html>";', '  h += "</div>";\n  if (htmlOnly) return h + "</body></html>";'), ('    const canvas = await window.html2canvas(doc.body, { scale: 2, backgroundColor: "#ffffff" });\n    const pdf = new window.jspdf.jsPDF({ unit: "mm", format: "a4" });', '    const canvas = await window.html2canvas(doc.querySelector(".page") || doc.body, { scale: 2, backgroundColor: "#ffffff" });\n    const pdf = new window.jspdf.jsPDF({ unit: "mm", format: "a4" });'), ('  frame.style.cssText = "position:fixed;left:-10000px;top:0;width:718px;height:1400px;border:0";', '  frame.style.cssText = "position:fixed;left:-10000px;top:0;width:760px;height:1400px;border:0";')]:
    assert s.count(o) == 1; s = s.replace(o, n)
open(p, "w").write(s)
print("ok")
