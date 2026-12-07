# Rota Leads: "Name on the Rota Report" (e.g. "Ramki & Deepa Family"), set in Members; shown only in
# the Rota Lead box of the Rota Report PDF/print. The stored rota lead (their member name) is unchanged.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''  DONOR_BOOK.list = donors || [];''', '''  DONOR_BOOK.list = donors || [];
  MEMBER_BOOK.list = members || [];''')
sub('''const DONOR_BOOK = { list: [] };''', '''const DONOR_BOOK = { list: [] };
const MEMBER_BOOK = { list: [] };                      // set by App on each render
// A Rota Lead's name as shown on the Rota Report ("Ramki & Deepa Family"), else their name
const leadReportName = name => { const m = MEMBER_BOOK.list.find(x => (x.name || "").trim().toLowerCase() === String(name || "").trim().toLowerCase());
  return (m && (m.reportName || "").trim()) || name; };''')
sub('''          <label className="flex items-start gap-2 p-3 rounded-lg border border-amber-200 bg-amber-50 cursor-pointer">
            <input type="checkbox" checked={!!form.isAdmin}''', '''          {form.role === "primary" && <Field label="Name on the Rota Report" value={form.reportName||""} onChange={v=>setForm({...form,reportName:v})} placeholder="e.g. Ramki & Deepa Family"/>}
          <label className="flex items-start gap-2 p-3 rounded-lg border border-amber-200 bg-amber-50 cursor-pointer">
            <input type="checkbox" checked={!!form.isAdmin}''')
sub('''    + [["Rota Lead", s.rotaLead], ["Rota Support", s.rotaSupport]''', '''    + [["Rota Lead", leadReportName(s.rotaLead)], ["Rota Support", s.rotaSupport]''')
open(p, "w").write(s)
print("ok")
