# Standing orders: names shown as the Donors list has them (the donor's name is the final name), a one-tap
# "use the donor names", and Upload Excel → match each sheet row to a standing order in the app → its amount is
# saved on that entry (the sheet's name is not kept).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)

sub('''  const rows = list.slice().sort((a, b) => (soActive(b, now) - soActive(a, now)) || a.name.localeCompare(b.name));''',
'''  // the donor each standing order belongs to (by name, an earlier spelling, or phone): their name is the one shown
  const findDonor = donorIndex(donors);
  const nameOf = o => { const d = findDonor(o.name, o.contact); return d ? d.name : o.name; };
  const renamed = list.filter(o => nameOf(o) !== o.name);
  const useDonorNames = () => { upList(list.map(o => ({ ...o, name: nameOf(o) }))); showToast(renamed.length + " name" + (renamed.length === 1 ? "" : "s") + " now as in the Donors list"); };
  const rows = list.slice().sort((a, b) => (soActive(b, now) - soActive(a, now)) || nameOf(a).localeCompare(nameOf(b)));

  // ── Upload Excel: each row of the sheet is matched to a standing order already in the app ──
  const [imp, setImp] = useState(null);          // { file, since, rows:[{ name, amount, pick, how }] }
  const fileRef = React.useRef(null);
  const words = n => donorKeyOf(n).replace(/[^a-z ]/g, " ").split(/\\s+/).filter(w => w.length > 1 && !["dr", "mr", "mrs", "ms", "sri", "smt"].includes(w));
  const guess = name => {
    const k = donorKeyOf(name), d = findDonor(name);
    const exact = list.find(o => donorKeyOf(o.name) === k || donorKeyOf(nameOf(o)) === k || (d && findDonor(o.name, o.contact) === d));
    if (exact) return { pick: exact.id, how: "same" };
    const w = words(name); let best = null, bs = 0;
    list.forEach(o => { const ow = words(o.name).concat(words(nameOf(o)));
      const sc = w.filter(x => ow.includes(x)).length + w.filter(x => x.length === 1 || ow.some(y => y.length > 2 && x.length > 2 && (y.startsWith(x) || x.startsWith(y)))).length * 0.5;
      if (sc > bs) { bs = sc; best = o; } });
    return bs >= 1 ? { pick: best.id, how: "guess" } : { pick: "", how: "" };
  };
  const readFile = async file => {
    if (!file) return;
    try {
      const X = await loadXLSX();
      const wb = X.read(await file.arrayBuffer(), { type: "array" });
      const sh = wb.SheetNames.find(n => /standing/i.test(n)) || wb.SheetNames[0];
      const raw = X.utils.sheet_to_json(wb.Sheets[sh], { defval: "" });
      const col = (r, re) => Object.keys(r).find(k => re.test(k));
      const out = raw.map(r => { const nk = col(r, /name|devotee|donor/i), ak = col(r, /amount|£|per month|monthly/i);
        const name = String(nk ? r[nk] : "").trim(), amount = parseFloat(String(ak ? r[ak] : "").replace(/[£,\\s]/g, ""));
        return { name, amount: amount > 0 ? amount.toFixed(2) : "" }; }).filter(r => r.name);
      if (!out.length) return showToast("No names found — the sheet needs a Name column and an Amount column", "error");
      setImp({ file: file.name + (wb.SheetNames.length > 1 ? " · sheet " + sh : ""), since: thisYear + "-01", rows: out.map(r => ({ ...r, ...guess(r.name) })) });
      setOpen(true);
    } catch (e) { showToast(e.message || "Couldn't read that file", "error"); }
    if (fileRef.current) fileRef.current.value = "";
  };
  const setRow = (i, k, v) => setImp({ ...imp, rows: imp.rows.map((r, j) => j === i ? { ...r, [k]: v, ...(k === "pick" ? { how: "picked" } : {}) } : r) });
  const twice = imp ? imp.rows.map(r => r.pick).filter((x, i, a) => x && x !== "new" && a.indexOf(x) !== i) : [];
  const applyImport = () => {
    const use = imp.rows.filter(r => r.pick && r.pick !== "skip");
    if (twice.length) return showToast("Two sheet rows are matched to the same person — change one", "error");
    if (use.some(r => !r.amount)) return showToast("A matched row has no amount — enter it or set the row to Skip", "error");
    let out = list.map(o => ({ ...o, name: nameOf(o) }));
    use.filter(r => r.pick !== "new").forEach(r => { out = out.map(o => o.id === r.pick ? { ...o, amount: (parseFloat(r.amount) || 0).toFixed(2), from: o.from || imp.since } : o); });
    const added = use.filter(r => r.pick === "new");
    added.forEach(r => out.push({ id: uid(), name: r.name, amount: (parseFloat(r.amount) || 0).toFixed(2), from: imp.since, until: "", notes: "" }));
    upList(out);
    if (added.length && upDonors) { const nd = added.filter(r => !findDonor(r.name)).map(r => ({ id: uid(), name: r.name }));
      if (nd.length) upDonors([...donors, ...nd].sort((a, b) => a.name.localeCompare(b.name))); }
    setImp(null); showToast((use.length - added.length) + " amount" + (use.length - added.length === 1 ? "" : "s") + " updated" + (added.length ? " · " + added.length + " added" : "")); };''')

# buttons and the review screen
sub('''          {!form && <button onClick={() => setForm(blank)} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ Standing order</button>}
        </div>''', '''          {!form && !imp && <><input ref={fileRef} type="file" accept=".xlsx,.xls,.csv" className="hidden" onChange={e => readFile(e.target.files[0])}/>
            <button onClick={() => fileRef.current && fileRef.current.click()} className="bg-white border border-indigo-300 text-indigo-700 hover:bg-indigo-50 px-3 py-2 rounded-xl text-xs font-bold">⬆ Upload Excel</button>
            <button onClick={() => setForm(blank)} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ Standing order</button></>}
        </div>
        {renamed.length > 0 && !imp && <div className="text-xs bg-indigo-50 border border-indigo-200 rounded-lg px-3 py-2 flex items-center gap-2 flex-wrap">
          <span className="flex-1 min-w-[12rem] text-indigo-900">{renamed.length} name{renamed.length === 1 ? " is" : "s are"} spelt differently in the Donors list — shown here as the donor's name.</span>
          <button onClick={useDonorNames} className="bg-indigo-600 text-white px-3 py-1.5 rounded-lg font-bold">Save the donor names</button></div>}
        {imp && (
          <div className="border-2 border-indigo-200 rounded-xl p-3 space-y-2 bg-indigo-50/40">
            <div className="flex items-center gap-2 flex-wrap">
              <div className="flex-1 min-w-[12rem]"><div className="text-sm font-bold text-slate-800">Match the sheet to the standing orders in the app</div>
                <div className="text-[11px] text-slate-500">{imp.file} · {imp.rows.length} rows. Pick who each row is; their amount is saved on that person and the sheet's name is not kept.</div></div>
              <label className="text-[11px] font-semibold text-slate-600">Paying since (if no start month)<input type="month" value={imp.since} onChange={e => setImp({ ...imp, since: e.target.value })} className={ic}/></label>
            </div>
            <div className="text-[11px] flex gap-3 flex-wrap text-slate-600"><span><b className="text-emerald-700">{imp.rows.filter(r => r.how === "same").length}</b> same name</span>
              <span><b className="text-amber-700">{imp.rows.filter(r => r.how === "guess").length}</b> suggested — check</span><span><b className="text-red-600">{imp.rows.filter(r => !r.pick).length}</b> to pick</span></div>
            <div className="divide-y divide-slate-200 bg-white rounded-lg border border-slate-200">
              {imp.rows.map((r, i) => (
                <div key={i} className={"px-2 py-1.5 grid grid-cols-1 sm:grid-cols-[minmax(0,1fr)_6rem_minmax(0,1.3fr)] gap-1.5 sm:gap-2 items-center " + (r.how === "guess" ? "bg-amber-50" : !r.pick ? "bg-red-50/50" : "")}>
                  <div className="text-sm text-slate-700 min-w-0 truncate" title={r.name}>{r.name}</div>
                  <input type="number" min="0" step="0.01" value={r.amount} onChange={e => setRow(i, "amount", e.target.value)} placeholder="£ a month" className={ic}/>
                  <select value={r.pick} onChange={e => setRow(i, "pick", e.target.value)} className={ic + (twice.includes(r.pick) ? " border-red-400" : "")}>
                    <option value="">Choose who this is…</option>
                    {list.slice().sort((a, b) => nameOf(a).localeCompare(nameOf(b))).map(o => <option key={o.id} value={o.id}>{nameOf(o)}{soAmt(o) ? " · now " + gbpRate(soAmt(o)) : ""}</option>)}
                    <option value="new">＋ New standing order: {r.name}</option>
                    <option value="skip">— Skip this row</option>
                  </select>
                </div>))}
            </div>
            {twice.length > 0 && <p className="text-xs text-red-600">Two rows are matched to the same person (red) — change one.</p>}
            <div className="flex gap-2 justify-end">
              <button onClick={() => setImp(null)} className="text-xs text-slate-600 border border-slate-300 bg-white px-4 py-2 rounded-lg">Cancel</button>
              <button onClick={applyImport} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-xs font-bold">Save {imp.rows.filter(r => r.pick && r.pick !== "skip").length} amounts</button></div>
          </div>)}''')
sub('''                    <td className="px-2 py-2"><div className={"font-medium " + (on ? "text-slate-800" : "")}>{o.name}</div>''',
    '''                    <td className="px-2 py-2"><div className={"font-medium " + (on ? "text-slate-800" : "")}>{nameOf(o)}</div>''')
open(p, "w").write(s); print("ok")
