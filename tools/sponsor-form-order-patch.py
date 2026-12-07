# Sponsorship form: what's being sponsored first (item, amount, how often, dates, budget), then the sponsor.
# "Save & add another sponsor" keeps the item, amount, how often and budget, clearing the sponsor and dates.
# Sponsoring lists only the items from "Items that can be sponsored" (no services, no new-item option).
# Item report merged into All sponsorships: picking an item shows its summary, and the PDF is that item's report.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)

# ── form ──
a = s.index('''  return (
    <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-4 grid sm:grid-cols-2 gap-3">
      <label className={lbl}>Donor name *''')
b = s.index("\n}\n", a)
body = s[a:b]
def cut(start, end):
    i = body.index(start); j = body.index(end, i) + len(end); return body[i:j]
donorBlock = cut('''      <label className={lbl}>Donor name *''', '''          Keep these Sankalpam details for future (untick for this sponsorship only)</label></div>''')
howOften = cut('''      <label className={lbl}>How often''', '''      </>)}''')
budgetBlock = cut('''      {budgetChoices.length > 0 && (''', '''        </div>
      )}''')
area = '''  const curArea = (f.itemKey || "").startsWith("a:") ? items.find(a => a.id === f.itemKey.slice(2)) : null;
  // only items added under "Items that can be sponsored" (not services); the current one when editing
  const choices = items.filter(a => !a.serviceId || (initial.itemKey === "a:" + a.id));
  const already = curArea ? (curArea.donations || []).filter(d => d.id !== f.id) : [];
'''
new = area + '''  return (
    <div className="space-y-3">
      <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-4 grid sm:grid-cols-2 gap-3">
      <div className="sm:col-span-2 text-xs font-extrabold uppercase tracking-wider text-indigo-700">1 · What is being sponsored</div>
      <label className={lbl}>Sponsoring *
        <select value={f.itemKey} onChange={e=>setF({...f,itemKey:e.target.value})} className={ic}>
          <option value="">Choose an item…</option>
          {choices.slice().sort((x, y) => x.name.localeCompare(y.name)).map(a => <option key={a.id} value={"a:"+a.id}>{a.name}</option>)}
        </select>
        {choices.length === 0 && <span className="text-[11px] font-normal text-amber-700">Add items first under “Items that can be sponsored” below</span>}</label>
      <label className={lbl}>Amount paid £ *<input type="number" min="0" step="0.01" value={f.amount} onChange={e=>setF({...f,amount:e.target.value})} placeholder="e.g. 51.00" className={ic}/></label>
''' + howOften + "\n" + budgetBlock + '''
      {already.length > 0 && <div className="sm:col-span-2 text-xs text-slate-600 bg-white border border-indigo-100 rounded-lg px-2 py-1.5">Already sponsoring {curArea.name}: {already.map(d => { const d0 = ((d.rotaDates && d.rotaDates.length ? d.rotaDates : sponsorDates(d)).slice().sort())[0]; return d.donor + (d0 ? " (" + shortDay(d0) + ")" : ""); }).join(", ")}</div>}
      <div className="sm:col-span-2 text-xs text-slate-500">{dates.length ? "Covers " + dates.length + " day" + (dates.length>1?"s":"") + ": " + shortDay(dates[0]) + (dates.length > 1 ? " – " + shortDay(dates[dates.length-1]) : "") : "No dates yet"}</div>
      </div>
      <div className="bg-white border border-slate-200 rounded-xl p-4 grid sm:grid-cols-2 gap-3">
      <div className="sm:col-span-2 text-xs font-extrabold uppercase tracking-wider text-slate-600">2 · Sponsor</div>
''' + donorBlock + '''
      <label className={lbl+" sm:col-span-2"}>Notes<input value={f.notes||""} onChange={e=>setF({...f,notes:e.target.value})} placeholder="Optional" className={ic}/></label>
      </div>
      <div className="flex gap-2 flex-wrap">
        <button onClick={() => save(false)} className="flex-1 min-w-[9rem] bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg py-2 text-sm font-bold">{initial.id ? "Save changes" : "Add sponsorship"}</button>
        {!initial.id && <button onClick={() => save(true)} className="flex-1 min-w-[9rem] bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg py-2 text-sm font-bold">Save &amp; add another sponsor{curArea ? " for " + curArea.name : ""}</button>}
        <button onClick={onCancel} className="flex-1 min-w-[6rem] bg-white border border-slate-200 text-slate-600 rounded-lg py-2 text-sm font-medium">Cancel</button>
      </div>
    </div>'''
s = s[:a] + new + "\n  );" + s[b:]
sub('''  const save = () => {
    if (!f.donor.trim()) return showToast("Enter the donor's name","error");
    if (!f.itemKey) return showToast("Choose what they are sponsoring","error");''', '''  const save = again => {
    if (!f.itemKey) return showToast("Choose what is being sponsored","error");
    if (!f.donor.trim()) return showToast("Enter the sponsor's name","error");''')
sub('''budgetLinks: links.map(l => ({ budgetId: l.budgetId, ...(l.lineId ? { lineId: l.lineId } : {}), amount: parseFloat(l.amount).toFixed(2) })) });
  };''', '''budgetLinks: links.map(l => ({ budgetId: l.budgetId, ...(l.lineId ? { lineId: l.lineId } : {}), amount: parseFloat(l.amount).toFixed(2) })) }, again);
  };''')

# ── parent: save & add another; item report merged ──
sub('''  const saveRecord = rec => {''', '''  const saveRecord = (rec, again) => {''')
sub('''    upSponsorships(list); setForm(null);''', '''    upSponsorships(list);
    setForm(again ? { ...blank, itemKey: "a:" + areaId, amount: rec.amount, frequency: rec.frequency, customWeeks: rec.customWeeks || "",
      budgetLinks: rec.budgetLinks || [], _n: ((form && form._n) || 0) + 1 } : null);''')
sub('''{form && <SponsorshipForm key={form.id || "new"}''', '''{form && <SponsorshipForm key={form.id || "new" + (form._n || 0)}''')
sub('''  const rep = records.filter(r => r.areaId === reportItem);
  const repArea = items.find(a => a.id === reportItem);''', '''  const rep = records.filter(r => r.areaId === itemFilter);
  const repArea = items.find(a => a.id === itemFilter);''')
sub('''          {shown.length > 0 && <button onClick={listPdf} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-1.5 rounded-lg font-bold">🖨 PDF</button>}''',
    '''          {shown.length > 0 && <button onClick={repArea ? reportPdf : listPdf} className="text-xs bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 px-3 py-1.5 rounded-lg font-bold">🖨 {repArea ? repArea.name + " report" : "PDF"}</button>}
        </div>
        {repArea && <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          {[["Sponsors", new Set(rep.map(r=>r.donor.toLowerCase())).size], ["Total paid", gbp0(rep.reduce((t,r)=>t+parseFloat(r.amount||0),0))],
            ["Days covered", rep.reduce((t,r)=>t+r.dates.length,0)], ["Days still to come", rep.reduce((t,r)=>t+(r.dates.length-r.done),0)]].map(([l,v]) => (
            <div key={l} className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">{repArea.name} · {l}</div><div className="text-lg font-black text-slate-800">{v}</div></div>))}</div>}
        <div className="hidden">''')
# drop the Item report section
a = s.index('''      {/* Item-wise report */}''')
b = s.index('''      {/* Items people can sponsor */}''', a)
s = s[:a] + s[b:]
open(p, "w").write(s)
print("ok")
