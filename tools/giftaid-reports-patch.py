#!/usr/bin/env python3
"""Finance › Gift Aid report: Excel (list + HMRC schedule sheets) and PDF downloads, for the month shown."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
def rep(old, new):
    global s
    if s.count(old) != 1: sys.exit("match count %d for: %s" % (s.count(old), old[:80]))
    s = s.replace(old, new)

rep('function GiftAidPanel({ sheets, bookings=[], sponsorships=[], inMonth=()=>true }) {',
    'function GiftAidPanel({ sheets, bookings=[], sponsorships=[], inMonth=()=>true, period="All time", config={}, showToast=()=>{} }) {')

rep('''    a.download = "gift-aid-donations.csv"; a.click();
  };
''', '''    a.download = "gift-aid-donations.csv"; a.click();
  };
  // Excel and PDF reports of the same rows (what the totals cover)
  const org = config.fullName || config.orgName || "";
  const amt = d => Math.round(parseFloat(d.amount || 0) * 100) / 100;
  const claimOf = d => Math.round(parseFloat(d.amount || 0) * 25) / 100;
  const longDate = d => { const x = new Date((d || "").slice(0, 10) + "T12:00:00"); return isNaN(x) ? "" : x.toLocaleDateString("en-GB", { day:"2-digit", month:"short", year:"numeric" }); };
  const madeOn = new Date().toLocaleDateString("en-GB", { day:"numeric", month:"long", year:"numeric" });
  const fileBase = "Gift Aid report - " + period.replace(/[\\/\\\\:*?"<>|]/g, "-");
  const leftOut = all.length - rows.length;   // Book Pooja donations not ticked in
  const excel = async () => {
    try {
      const X = await loadXLSX();
      const head = [[(org ? org + " — " : "") + "Gift Aid report"], ["Period: " + period + "  ·  made " + madeOn],
        [rows.length + " donation" + (rows.length !== 1 ? "s" : "") + "  ·  total £" + total.toFixed(2) + "  ·  Gift Aid claim (25%) £" + (total * 0.25).toFixed(2)]]
        .concat(leftOut ? [[leftOut + " Book Pooja donation" + (leftOut !== 1 ? "s" : "") + " not included (tick them in on the Finance screen once the money has arrived)"]] : []).concat([[]]);
      const ws = X.utils.aoa_to_sheet(head);
      const list = rows.map(d => ({ "Date": longDate(d.sheetDate), "Donor": d.name || "", "House name or number": d.gaHouse || "",
        "Postcode": (d.gaPostcode || "").toUpperCase(), "From": d.source || "", "Donation (£)": amt(d), "Gift Aid claim 25% (£)": claimOf(d) }));
      list.push({ "Date": "", "Donor": "TOTAL", "House name or number": "", "Postcode": "", "From": "", "Donation (£)": Math.round(total * 100) / 100, "Gift Aid claim 25% (£)": Math.round(total * 25) / 100 });
      X.utils.sheet_add_json(ws, list, { origin: "A" + (head.length + 1) });
      ws["!cols"] = [{ wch:13 }, { wch:28 }, { wch:22 }, { wch:11 }, { wch:30 }, { wch:13 }, { wch:20 }];
      const hm = X.utils.json_to_sheet(rows.map(d => { const parts = (d.name || "").trim().split(/\\s+/); const last = parts.length > 1 ? parts.pop() : "";
        return { "Title": "", "First name": parts.join(" "), "Last name": last, "House name or number": d.gaHouse || "", "Postcode": (d.gaPostcode || "").toUpperCase(),
          "Aggregated donations": "", "Sponsored event": "", "Donation date": ddmmyy(d.sheetDate), "Amount": amt(d) }; }));
      hm["!cols"] = [{ wch:7 }, { wch:18 }, { wch:18 }, { wch:22 }, { wch:11 }, { wch:20 }, { wch:16 }, { wch:13 }, { wch:10 }];
      const wb = X.utils.book_new(); X.utils.book_append_sheet(wb, ws, "Gift Aid report"); X.utils.book_append_sheet(wb, hm, "HMRC schedule");
      X.writeFile(wb, fileBase + ".xlsx");
    } catch (e) { showToast(e.message || "Couldn't make the spreadsheet", "error"); }
  };
  const pdf = async () => {
    try {
      await loadScriptOnce("https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js", () => window.jspdf);
      const doc = new window.jspdf.jsPDF({ unit:"mm", format:"a4" });
      const C = [{ t:"Date", x:14, w:21 }, { t:"Donor", x:36, w:40 }, { t:"House", x:77, w:25 }, { t:"Postcode", x:103, w:19 },
        { t:"From", x:123, w:36 }, { t:"Donation £", x:177, r:true }, { t:"Claim £", x:196, r:true }];
      let y = 16;
      doc.setFont("helvetica", "bold"); doc.setFontSize(15); doc.text(org || "Gift Aid report", 14, y); y += 7;
      doc.setFontSize(12); doc.setTextColor(4, 120, 87); doc.text("Gift Aid report", 14, y); doc.setTextColor(0); y += 6;
      doc.setFont("helvetica", "normal"); doc.setFontSize(9.5); doc.setTextColor(90);
      doc.text("Period: " + period + "   ·   made " + madeOn, 14, y); y += 6;
      doc.setFillColor(236, 253, 245); doc.setDrawColor(167, 243, 208); doc.roundedRect(14, y, 182, 13, 2, 2, "FD");
      doc.setTextColor(0); doc.setFontSize(10);
      doc.text(rows.length + " donation" + (rows.length !== 1 ? "s" : ""), 18, y + 8.3);
      doc.text("Total donations £" + total.toFixed(2), 70, y + 8.3);
      doc.setFont("helvetica", "bold"); doc.setTextColor(4, 120, 87); doc.text("Gift Aid claim (25%) £" + (total * 0.25).toFixed(2), 192, y + 8.3, { align:"right" });
      doc.setTextColor(0); y += 19;
      const header = () => { doc.setFillColor(241, 245, 249); doc.rect(14, y - 4.5, 182, 7, "F"); doc.setFont("helvetica", "bold"); doc.setFontSize(8.5); doc.setTextColor(71, 85, 105);
        C.forEach(c => doc.text(c.t, c.x, y, c.r ? { align:"right" } : undefined)); doc.setTextColor(0); doc.setFont("helvetica", "normal"); y += 6; };
      header();
      rows.forEach((d, i) => {
        const cells = [longDate(d.sheetDate), d.name || "", d.gaHouse || "", (d.gaPostcode || "").toUpperCase(), d.source || ""].map((v, k) => doc.splitTextToSize(String(v), C[k].w));
        const h = Math.max(...cells.map(c => c.length)) * 3.8 + 1.6;
        if (y + h > 282) { doc.addPage(); y = 16; header(); }
        if (i % 2) { doc.setFillColor(248, 250, 252); doc.rect(14, y - 3.6, 182, h, "F"); }
        doc.setFontSize(8.5); cells.forEach((c, k) => doc.text(c, C[k].x, y));
        doc.text(amt(d).toFixed(2), C[5].x, y, { align:"right" }); doc.text(claimOf(d).toFixed(2), C[6].x, y, { align:"right" });
        y += h;
      });
      if (y + 12 > 282) { doc.addPage(); y = 16; }
      doc.setDrawColor(148, 163, 184); doc.line(14, y - 2.5, 196, y - 2.5); y += 2;
      doc.setFont("helvetica", "bold"); doc.setFontSize(9.5); doc.text("TOTAL", C[1].x, y);
      doc.text(total.toFixed(2), C[5].x, y, { align:"right" }); doc.text((total * 0.25).toFixed(2), C[6].x, y, { align:"right" }); y += 9;
      doc.setFont("helvetica", "normal"); doc.setFontSize(8); doc.setTextColor(100);
      const notes = ["Every donation listed has a Gift Aid declaration (UK taxpayer, house name or number and postcode). The claim is 25% of the donations."]
        .concat(leftOut ? [leftOut + " Book Pooja donation" + (leftOut !== 1 ? "s are" : " is") + " not included — tick them in on the Finance screen once the money has arrived."] : []);
      notes.forEach(n => { const L = doc.splitTextToSize(n, 182); if (y + L.length * 3.6 > 288) { doc.addPage(); y = 16; } doc.text(L, 14, y); y += L.length * 3.6 + 1.5; });
      const pages = doc.getNumberOfPages();
      for (let p = 1; p <= pages; p++) { doc.setPage(p); doc.setFontSize(7.5); doc.setTextColor(140);
        doc.text((org ? org + " · " : "") + "Gift Aid report · " + period, 14, 291); doc.text("Page " + p + " of " + pages, 196, 291, { align:"right" }); }
      doc.save(fileBase + ".pdf");
    } catch (e) { showToast(e.message || "Couldn't make the PDF", "error"); }
  };
''')

rep('''        {rows.length > 0 && <button onClick={csv} className="bg-emerald-600 hover:bg-emerald-700 text-white px-3 py-2 rounded-xl text-xs font-bold">⬇ CSV for HMRC</button>}''',
'''        {rows.length > 0 && <div className="flex gap-1.5 flex-wrap">
          <button onClick={excel} className="bg-emerald-600 hover:bg-emerald-700 text-white px-3 py-2 rounded-xl text-xs font-bold" title="Spreadsheet: the report, plus a sheet in HMRC's schedule columns">⬇ Excel</button>
          <button onClick={pdf} className="bg-rose-600 hover:bg-rose-700 text-white px-3 py-2 rounded-xl text-xs font-bold" title="A4 report to print or share">⬇ PDF</button>
          <button onClick={csv} className="bg-white border border-emerald-300 text-emerald-700 hover:bg-emerald-50 px-3 py-2 rounded-xl text-xs font-bold">⬇ CSV for HMRC</button></div>}''')

rep('''<GiftAidPanel sheets={sorted} sponsorships={sponsorships} inMonth=''',
    '''<GiftAidPanel config={config} showToast={showToast} period={filterMonth==="all" ? "All time" : ((months.find(function(m){ return m.key === filterMonth; }) || {}).label || filterMonth)} sheets={sorted} sponsorships={sponsorships} inMonth=''')
P.write_text(s)
print("Gift Aid Excel/PDF patch applied")
