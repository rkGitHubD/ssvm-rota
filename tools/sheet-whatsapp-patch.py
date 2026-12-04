# Rota Sheet: send the sheet as a PDF on WhatsApp, from the sheet list (closed
# sheets) and from the sheet's own toolbar. Same two-tap flow as the rota
# schedule: first tap makes the PDF, second tap opens the share menu (on a
# computer the PDF is downloaded and WhatsApp opens with the message).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()

def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:80]
    s = s.replace(old, new)

sub('function printRotaSheet(s, { config = {}, rotaSheets = [], sponsorships = [] } = {}) {',
    'function printRotaSheet(s, { config = {}, rotaSheets = [], sponsorships = [], htmlOnly = false } = {}) {')
sub('''  // Shrink to one A4 page (277mm of printable height at 96dpi ≈ 1046px)
  h += "<button class='noprint' onclick='window.print()''',
'''  if (htmlOnly) return h + "</body></html>";
  // Shrink to one A4 page (277mm of printable height at 96dpi ≈ 1046px)
  h += "<button class='noprint' onclick='window.print()''')

# PDF maker + reusable two-tap WhatsApp button, after the schedule PDF maker
sub('''// ─── Generate a year's rota ─''', '''// One Rota Sheet as a one-page A4 PDF file
async function rotaSheetPdf(sheet, opts) {
  await loadScriptOnce("https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js", () => window.html2canvas);
  await loadScriptOnce("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js", () => window.jspdf);
  const frame = document.createElement("iframe");
  frame.style.cssText = "position:fixed;left:-10000px;top:0;width:800px;height:1200px;border:0";
  document.body.appendChild(frame);
  try {
    const doc = frame.contentDocument;
    doc.open(); doc.write(printRotaSheet(sheet, { ...opts, htmlOnly: true })); doc.close();
    await new Promise(r => setTimeout(r, 400));
    const canvas = await window.html2canvas(doc.body, { scale: 2, backgroundColor: "#ffffff" });
    const pdf = new window.jspdf.jsPDF({ unit: "mm", format: "a4" });
    let w = 190, h = canvas.height * w / canvas.width;
    if (h > 277) { w = w * 277 / h; h = 277; }                     // fit one page
    pdf.addImage(canvas.toDataURL("image/jpeg", 0.92), "JPEG", (210 - w) / 2, 10, w, h);
    return new File([pdf.output("blob")], "Rota Sheet " + (sheet.date || "") + ".pdf", { type: "application/pdf" });
  } finally { frame.remove(); }
}

// Two taps: make the PDF, then share it (a share needs a fresh tap on phones)
function WaPdfButton({ make, text, showToast, small = false }) {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const go = async e => {
    e && e.stopPropagation();
    if (!file) {
      setBusy(true);
      try { setFile(await make()); } catch (err) { showToast(err.message || "Couldn't make the PDF", "error"); }
      setBusy(false);
      return;
    }
    try {
      if (navigator.canShare && navigator.canShare({ files: [file] })) {
        await navigator.share({ files: [file], title: file.name, text });   // pick WhatsApp in the share menu
      } else {
        const a = document.createElement("a"); a.href = URL.createObjectURL(file); a.download = file.name; a.click();
        window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank");
        showToast("PDF saved to Downloads — in WhatsApp tap 📎 and choose the file");
      }
      setFile(null);
    } catch (err) { if (err.name !== "AbortError") showToast(err.message || "Couldn't share the PDF", "error"); }
  };
  const size = small ? "text-xs px-2.5 py-1.5 rounded-lg" : "text-sm px-3 py-1.5 rounded-lg";
  return (
    <button onClick={go} disabled={busy} title="Send the PDF on WhatsApp"
      className={"bg-[#25D366] hover:bg-[#1EBE5A] text-white font-semibold flex items-center gap-1.5 whitespace-nowrap disabled:opacity-60 " + size + (file ? " animate-pulse" : "")}>
      <WhatsAppIcon className={small ? "w-4 h-4" : "w-4 h-4"}/>{busy ? "Making PDF…" : file ? "Send PDF" : "WhatsApp"}
    </button>
  );
}
const sheetWaText = (sh, config) => (config.fullName || config.orgName || "") + " — Rota Sheet " +
  (sh.date ? new Date(sh.date + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short", year:"numeric" }) : "");

// ─── Generate a year's rota ─''')

# Sheet list: next to Print on closed sheets
sub('''                      className="text-xs bg-indigo-50 border border-indigo-200 text-indigo-600 px-2.5 py-1.5 rounded-lg hover:bg-indigo-100 font-medium">🖨 Print</button>
                  )}''', '''                      className="text-xs bg-indigo-50 border border-indigo-200 text-indigo-600 px-2.5 py-1.5 rounded-lg hover:bg-indigo-100 font-medium">🖨 Print</button>
                  )}
                  {s.status==="closed" && <WaPdfButton small showToast={showToast} text={sheetWaText(s, config)} make={()=>rotaSheetPdf(s, { config, rotaSheets, sponsorships })}/>}''')

# Sheet toolbar (laptop form)
sub('''            className="text-sm bg-indigo-50 border border-indigo-200 text-indigo-700 px-3 py-1.5 rounded-lg hover:bg-indigo-100 font-semibold">🖨 Print / PDF</button>''',
'''            className="text-sm bg-indigo-50 border border-indigo-200 text-indigo-700 px-3 py-1.5 rounded-lg hover:bg-indigo-100 font-semibold">🖨 Print / PDF</button>
          <WaPdfButton showToast={showToast} text={sheetWaText(s, config)} make={()=>rotaSheetPdf(s, { config, rotaSheets, sponsorships })}/>''')

open(p, "w", encoding="utf-8").write(s)
print("patched", p)

# Let the toolbar wrap on narrow screens now that it has one more button
s = open(p, encoding="utf-8").read()
old = '''        <div className="flex gap-2 items-center">
          {onPhoneView && <button onClick={onPhoneView}'''
assert s.count(old) == 1
s = s.replace(old, '''        <div className="flex gap-2 items-center flex-wrap justify-end">
          {onPhoneView && <button onClick={onPhoneView}''')
open(p, "w", encoding="utf-8").write(s)
