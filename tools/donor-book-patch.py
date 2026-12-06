# Donors with family Sankalpam details: kept from sponsorships, editable table, and used
# wherever sponsors are listed (dashboard, WhatsApp, Rota Sheet).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)

sub("function MDSponsorships(", open("tools/donor-book.jsx").read() + "function MDSponsorships(")
# App keeps the book current
sub('''  const upDonors       = v => { setDonors(v);       DB.set("rota-donors",       v); };''',
'''  const upDonors       = v => { setDonors(v);       DB.set("rota-donors",       v); };
  DONOR_BOOK.list = donors || [];''')

# Sankalpam text: gothram, own nakshatram, family
sub('''const sankalpamText = sp => [sp.gothram && "Gothram " + sp.gothram, sp.nakshatram && "Nakshatram " + sp.nakshatram].filter(Boolean).join(" · ");''',
'''const sankalpamText = sp => [sp.gothram && "Gothram " + sp.gothram, sp.nakshatram && "Nakshatram " + sp.nakshatram,
  familyText(sp.family) && "Family: " + familyText(sp.family)].filter(Boolean).join(" · ");''')
# sponsorsOn: carry family; fill gaps from the donor book
sub('''    if (had) { had.gothram = had.gothram || x.gothram || ""; had.nakshatram = had.nakshatram || x.nakshatram || ""; return; }
    byKey[k] = { ...x }; out.push(byKey[k]); };
  (sponsorships||[]).forEach(a => (a.donations||[]).forEach(d => { if ((d.rotaDates||[]).includes(date))
    add({ id: d.id, donor: d.donor || "", area: a.name, gothram: d.gothram || "", nakshatram: d.nakshatram || "" }); }));
  servicePaidOn(sheets, date).forEach(add);
  return out;''',
'''    if (had) { had.gothram = had.gothram || x.gothram || ""; had.nakshatram = had.nakshatram || x.nakshatram || "";
      if (!cleanFamily(had.family).length) had.family = x.family || []; return; }
    byKey[k] = { ...x }; out.push(byKey[k]); };
  (sponsorships||[]).forEach(a => (a.donations||[]).forEach(d => { if ((d.rotaDates||[]).includes(date))
    add({ id: d.id, donor: d.donor || "", area: a.name, gothram: d.gothram || "", nakshatram: d.nakshatram || "", family: d.family || [] }); }));
  servicePaidOn(sheets, date).forEach(add);
  out.forEach(x => { const b = donorFind(x.donor); if (!b) return;
    x.gothram = x.gothram || b.gothram || ""; x.nakshatram = x.nakshatram || b.nakshatram || "";
    if (!cleanFamily(x.family).length) x.family = b.family || []; });
  return out;''')

# Sponsorship form: family rows, filled from the donor's record
sub('''            setF(d ? { ...f, donor:v, contact: f.contact || d.contact || "", email: f.email || d.email || "", gothram: f.gothram || d.gothram || "", nakshatram: f.nakshatram || d.nakshatram || "" } : { ...f, donor:v }); }}''',
'''            setF(d ? { ...f, donor:v, contact: f.contact || d.contact || "", email: f.email || d.email || "", gothram: f.gothram || d.gothram || "", nakshatram: f.nakshatram || d.nakshatram || "",
              family: cleanFamily(f.family).length ? f.family : (d.family || []) } : { ...f, donor:v }); }}''')
sub('''      <label className={lbl}>Nakshatram<input value={f.nakshatram||""} onChange={e=>setF({...f,nakshatram:e.target.value})} placeholder="For the Sankalpam (optional)" className={ic}/></label>''',
'''      <label className={lbl}>Nakshatram<input value={f.nakshatram||""} onChange={e=>setF({...f,nakshatram:e.target.value})} placeholder="For the Sankalpam (optional)" className={ic}/></label>
      <div className="sm:col-span-2"><div className={lbl + " mb-1"}>Family for the Sankalpam <span className="font-normal text-slate-400">— kept with the donor for next time</span></div>
        <FamilyRows family={f.family || []} onChange={v => setF({ ...f, family: v })} ic={ic}/></div>''')
sub('''    onSave({ ...f, amount: parseFloat(f.amount).toFixed(2), rotaDates: dates,''',
'''    onSave({ ...f, family: cleanFamily(f.family), amount: parseFloat(f.amount).toFixed(2), rotaDates: dates,''')
sub('''  const blank = { donor:"", contact:"", email:"", gothram:"", nakshatram:"", itemKey:"",''',
'''  const blank = { donor:"", contact:"", email:"", gothram:"", nakshatram:"", family:[], itemKey:"",''')

# Saving a sponsorship keeps the donor's record up to date (latest details win)
sub('''    const det = { contact: rec.contact, email: rec.email, gothram: rec.gothram, nakshatram: rec.nakshatram };
    if (!have) nd = [...nd, { id: uid(), name: rec.donor.trim(), ...Object.fromEntries(Object.entries(det).filter(([, v]) => v)) }].sort((x, y) => x.name.localeCompare(y.name));
    else if (Object.entries(det).some(([k, v]) => v && !have[k])) nd = nd.map(d => d === have ? { ...d, ...Object.fromEntries(Object.entries(det).filter(([k, v]) => v && !d[k])) } : d);''',
'''    const det = Object.fromEntries(Object.entries({ contact: (rec.contact||"").trim(), email: (rec.email||"").trim(), gothram: (rec.gothram||"").trim(),
      nakshatram: (rec.nakshatram||"").trim(), family: cleanFamily(rec.family) }).filter(([, v]) => Array.isArray(v) ? v.length : v));
    if (!have) nd = [...nd, { id: uid(), name: rec.donor.trim(), ...det }].sort((x, y) => x.name.localeCompare(y.name));
    else if (Object.entries(det).some(([k, v]) => JSON.stringify(v) !== JSON.stringify(have[k]))) nd = nd.map(d => d === have ? { ...d, id: d.id || uid(), ...det } : d);''')

# The table, under the sponsorships card
sub('''        {form && <SponsorshipForm key={form.id || "new"} initial={form} items={items} sevas={sevas} budgets={budgets} donors={knownDonors} onSave={saveRecord} onCancel={()=>setForm(null)} showToast={showToast}/>}
      </div>''',
'''        {form && <SponsorshipForm key={form.id || "new"} initial={form} items={items} sevas={sevas} budgets={budgets} donors={knownDonors} onSave={saveRecord} onCancel={()=>setForm(null)} showToast={showToast}/>}
      </div>
      <DonorBook donors={donors} upDonors={upDonors} sponsorships={sponsorships} upSponsorships={upSponsorships} showToast={showToast}/>''')
open(p, "w").write(s)
print("ok")
