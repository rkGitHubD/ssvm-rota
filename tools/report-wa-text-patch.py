# WhatsApp text for a Rota Report: "SSVM Rota Report 06-Dec-26" (short name, short date).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
old = '''const sheetWaText = (sh, config) => (config.fullName || config.orgName || "") + " — Rota Report " +
  (sh.date ? new Date(sh.date + "T12:00:00").toLocaleDateString("en-GB", { weekday:"short", day:"numeric", month:"short", year:"numeric" }) : "");'''
assert s.count(old) == 1
s = s.replace(old, '''const sheetWaText = (sh, config) => { const d = String((sh || {}).date || "").slice(0, 10);
  const x = /^\\d{4}-\\d{2}-\\d{2}$/.test(d) ? new Date(d + "T12:00:00") : null;
  return ((config || {}).orgName || "SSVM") + " Rota Report" + (x ? " " + String(x.getDate()).padStart(2, "0") + "-"
    + x.toLocaleDateString("en-GB", { month: "short" }).slice(0, 3) + "-" + String(x.getFullYear()).slice(2) : ""); };''')
open(p, "w").write(s)
print("ok")
