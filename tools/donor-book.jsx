// ─── Donors and their Sankalpam details (app data "rota-donors") ─────────────
// [{ id, name, contact, email, gothram, nakshatram, family:[{ name, nakshatram }], notes }]
// Kept up to date from sponsorships; used to fill the Sankalpam wherever a sponsor appears.
const DONOR_BOOK = { list: [] };                       // set by App on each render
const donorKeyOf = n => (n || "").trim().toLowerCase();
const donorFind = name => DONOR_BOOK.list.find(d => donorKeyOf(d.name) === donorKeyOf(name)) || null;
const cleanFamily = fam => (fam || []).map(p => ({ name: (p.name || "").trim(), nakshatram: (p.nakshatram || "").trim() })).filter(p => p.name);
const familyText = fam => cleanFamily(fam).map(p => p.name + (p.nakshatram ? " (" + p.nakshatram + ")" : "")).join(", ");

// Family rows: name + nakshatram
function FamilyRows({ family = [], onChange, ic }) {
  const rows = family.length ? family : [];
  const set = (i, k, v) => onChange(rows.map((p, j) => j === i ? { ...p, [k]: v } : p));
  return (
    <div className="space-y-1.5">
      {rows.map((p, i) => (
        <div key={i} className="flex gap-1.5 items-center">
          <input value={p.name || ""} onChange={e => set(i, "name", e.target.value)} placeholder="Name" className={ic + " flex-1 min-w-0"}/>
          <input value={p.nakshatram || ""} onChange={e => set(i, "nakshatram", e.target.value)} placeholder="Nakshatram" className={ic + " flex-1 min-w-0"}/>
          <button type="button" onClick={() => onChange(rows.filter((_, j) => j !== i))} className="text-red-500 text-sm px-1.5" aria-label="Remove">✕</button>
        </div>))}
      <button type="button" onClick={() => onChange([...rows, { name: "", nakshatram: "" }])} className="text-xs font-bold text-indigo-600">+ Add family member</button>
    </div>
  );
}

function DonorBook({ donors = [], upDonors, sponsorships = [], upSponsorships, showToast }) {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [form, setForm] = useState(null);
  const [delId, setDelId] = useState(null);
  const uses = name => sponsorships.reduce((t, a) => t + (a.donations || []).filter(d => donorKeyOf(d.donor) === donorKeyOf(name)).length, 0);
  const rows = donors.filter(d => !q || [d.name, d.gothram, familyText(d.family), d.contact].join(" ").toLowerCase().includes(q.toLowerCase()))
    .slice().sort((a, b) => a.name.localeCompare(b.name));
  const withSk = donors.filter(d => d.gothram || d.nakshatram || cleanFamily(d.family).length).length;
  const ic = "border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const lbl = "text-xs font-semibold text-slate-600 flex flex-col gap-1";
  const save = () => {
    const name = (form.name || "").trim();
    if (!name) return showToast("Enter the donor's name", "error");
    if (donors.some(d => d.id !== form.id && donorKeyOf(d.name) === donorKeyOf(name))) return showToast(name + " is already in the list", "error");
    const rec = { id: form.id || uid(), name, contact: (form.contact || "").trim(), email: (form.email || "").trim(), gothram: (form.gothram || "").trim(),
      nakshatram: (form.nakshatram || "").trim(), family: cleanFamily(form.family), notes: (form.notes || "").trim() };
    Object.keys(rec).forEach(k => { if (rec[k] === "" || (Array.isArray(rec[k]) && !rec[k].length)) delete rec[k]; });
    const old = donors.find(d => d.id === form.id);
    upDonors((form.id ? donors.map(d => d.id === form.id ? rec : d) : [...donors, rec]).sort((a, b) => a.name.localeCompare(b.name)));
    // a corrected name is corrected on their sponsorships too
    if (old && old.name !== name && uses(old.name))
      upSponsorships(sponsorships.map(a => ({ ...a, donations: (a.donations || []).map(d => donorKeyOf(d.donor) === donorKeyOf(old.name) ? { ...d, donor: name } : d) })));
    setForm(null); showToast(form.id ? "Donor updated" : "Donor added");
  };
  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm">
      <button onClick={() => setOpen(!open)} className="w-full flex items-center gap-2 p-4 text-left flex-wrap">
        <span className="flex-1 min-w-[12rem]">
          <span className="font-bold text-slate-800">📇 Donors and Sankalpam details</span>
          <span className="block text-xs text-slate-500">{donors.length} donors · {withSk} with Sankalpam details — used on the dashboard, WhatsApp message and Rota Sheet</span>
        </span>
        <span className={"text-xs font-bold px-3 py-1.5 rounded-lg " + (open ? "bg-slate-100 text-slate-600" : "bg-indigo-50 text-indigo-700 border border-indigo-200")}>{open ? "Hide ▲" : "Show ▼"}</span>
      </button>
      {open && <div className="px-4 pb-4 space-y-3">
        <div className="flex gap-2 flex-wrap items-center">
          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search name, gothram, family…" className={ic + " flex-1 min-w-[10rem]"}/>
          {!form && <button onClick={() => setForm({ name: "", family: [] })} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ Donor</button>}
        </div>
        {form && (
          <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 grid sm:grid-cols-2 gap-2">
            <label className={lbl}>Name *<input value={form.name || ""} onChange={e => setForm({ ...form, name: e.target.value })} className={ic} autoFocus/></label>
            <label className={lbl}>Phone<input value={form.contact || ""} onChange={e => setForm({ ...form, contact: e.target.value })} inputMode="tel" className={ic}/></label>
            <label className={lbl}>Email<input value={form.email || ""} onChange={e => setForm({ ...form, email: e.target.value })} inputMode="email" className={ic}/></label>
            <label className={lbl}>Gothram (family)<input value={form.gothram || ""} onChange={e => setForm({ ...form, gothram: e.target.value })} className={ic}/></label>
            <label className={lbl}>Their nakshatram<input value={form.nakshatram || ""} onChange={e => setForm({ ...form, nakshatram: e.target.value })} className={ic}/></label>
            <label className={lbl}>Notes<input value={form.notes || ""} onChange={e => setForm({ ...form, notes: e.target.value })} className={ic}/></label>
            <div className="sm:col-span-2"><div className="text-xs font-semibold text-slate-600 mb-1">Family for the Sankalpam</div>
              <FamilyRows family={form.family || []} onChange={v => setForm({ ...form, family: v })} ic={ic}/></div>
            <div className="sm:col-span-2 flex gap-2">
              <button onClick={save} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-xs font-bold">{form.id ? "Save changes" : "Add donor"}</button>
              <button onClick={() => setForm(null)} className="text-xs text-slate-500 px-2">Cancel</button>
            </div>
          </div>)}
        {rows.length === 0 ? <p className="text-sm text-slate-400 text-center py-3">No donors{q ? " match" : " yet"}.</p> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm min-w-[640px]">
              <thead><tr className="border-b border-slate-200 bg-slate-50 text-xs text-slate-500 uppercase tracking-wider">
                <th className="text-left px-2 py-2">Donor</th><th className="text-left px-2">Gothram</th><th className="text-left px-2">Nakshatram</th>
                <th className="text-left px-2">Family</th><th className="text-right px-2">Sponsorships</th><th className="px-2"></th></tr></thead>
              <tbody>{rows.map(d => (
                <tr key={d.id || d.name} className="border-b border-slate-100 align-top">
                  <td className="px-2 py-2"><div className="font-medium text-slate-800">{d.name}</div>{d.contact && <div className="text-xs text-slate-400">{d.contact}</div>}</td>
                  <td className="px-2 py-2">{d.gothram || <span className="text-slate-300">—</span>}</td>
                  <td className="px-2 py-2">{d.nakshatram || <span className="text-slate-300">—</span>}</td>
                  <td className="px-2 py-2 text-xs text-slate-600">{familyText(d.family) || <span className="text-slate-300">—</span>}</td>
                  <td className="px-2 py-2 text-right">{uses(d.name) || "—"}</td>
                  <td className="px-2 py-2 text-right whitespace-nowrap">
                    {delId === d.id
                      ? <><button onClick={() => { upDonors(donors.filter(x => x.id !== d.id)); setDelId(null); showToast("Removed"); }} className="text-xs bg-red-600 text-white px-2 py-1 rounded">Remove</button> <button onClick={() => setDelId(null)} className="text-xs text-slate-500">Keep</button></>
                      : <><button onClick={() => setForm({ ...d, family: d.family || [] })} className="text-xs text-indigo-600 mr-2">Edit</button>
                          {uses(d.name) ? <span className="text-[11px] text-slate-400" title="Still on sponsorships">in use</span> : <button onClick={() => setDelId(d.id)} className="text-xs text-red-500">Remove</button>}</>}
                  </td>
                </tr>))}</tbody>
            </table>
          </div>)}
      </div>}
    </div>
  );
}

