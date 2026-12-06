# Rename "Rota Sheet" to "Rota Report" everywhere people see it (labels, tab, toasts, PDF
# title and file name, WhatsApp text). Code names and the data key (rota-sheets) stay.
import sys, re
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
pairs = [("Rota Sheets", "Rota Reports"), ("Rota Sheet", "Rota Report"), ("Rota sheets", "Rota reports"), ("Rota sheet", "Rota report"),
         ("rota sheets", "rota reports"), ("rota sheet", "rota report"),
         ("Sheet not found.", "Report not found."), ("Sheet closed", "Report closed"), ("Close Sheet", "Close Report"),
         ("Sheet Closed", "Report Closed"), ("Sheet reopened", "Report reopened"), ("Reopen Sheet", "Reopen Report"),
         ("Sheet is closed", "Report is closed"), ("Delete this sheet?", "Delete this report?"),
         ("before closing the sheet — otherwise the time you close the sheet is used", "before closing the report — otherwise the time you close the report is used"),
         ('" closed sheet"', '" closed report"'), ("entry on this sheet", "entry on this report"),
         ("Financial data appears once sheets are closed", "Financial data appears once Rota Reports are closed")]
for a, b in pairs:
    n = s.count(a); s = s.replace(a, b); print(n, a)
open(p, "w").write(s)
