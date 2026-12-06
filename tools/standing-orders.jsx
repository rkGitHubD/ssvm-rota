// ─── Monthly standing orders (Finance) ──────────────────────────────────────
// App data "rota-standingorders" = [{ id, name, amount (£ a month), from "YYYY-MM", until "YYYY-MM" | "", notes }]
// Each month an order is running counts towards the yearly budget of that year
// (its Running expenses line), as the months go by.
const ymOf = d => localDay(d).slice(0, 7);
const ymPrev = ym => { let [y, m] = ym.split("-").map(Number); m -= 1; if (!m) { m = 12; y -= 1; } return y + "-" + String(m).padStart(2, "0"); };
const soAmt = o => parseFloat(o.amount) || 0;
const soActive = (o, ym) => !!o.from && soAmt(o) > 0 && o.from <= ym && (!o.until || ym <= o.until);
const soMonthTotal = (list, ym) => (list || []).reduce((t, o) => t + (soActive(o, ym) ? soAmt(o) : 0), 0);
// Months of `year` the order runs, up to `upto` ("YYYY-MM") when given
const soMonths = (o, year, upto) => { let n = 0;
  for (let m = 1; m <= 12; m++) { const ym = year + "-" + String(m).padStart(2, "0"); if ((!upto || ym <= upto) && soActive(o, ym)) n++; } return n; };
// This month against last month, for the ▲ ▼ ▬ indicator
function soTrend(list) {
  const now = ymOf(new Date()), last = ymPrev(now);
  const a = soMonthTotal(list, now), b = soMonthTotal(list, last);
  const n = (list || []).filter(o => soActive(o, now)).length, nb = (list || []).filter(o => soActive(o, last)).length;
  return { now: a, last: b, donors: n, lastDonors: nb, dir: a > b ? "up" : a < b ? "down" : "same", diff: a - b };
}
function SoTrend({ t, small = false }) {
  const c = t.dir === "up" ? "text-emerald-600" : t.dir === "down" ? "text-red-600" : "text-slate-400";
  const sym = t.dir === "up" ? "▲" : t.dir === "down" ? "▼" : "▬";
  return <span className={c + " font-bold " + (small ? "text-[11px]" : "text-xs")} title="This month compared with last month">
    {sym} {t.dir === "same" ? "same as last month" : gbp0(Math.abs(t.diff)) + (t.dir === "up" ? " up" : " down") + " on last month"}</span>;
}

function StandingOrdersPanel({ list = [], upList, showToast }) {
  const [open, setOpen] = useState(false);
  const thisYear = new Date().getFullYear(), now = ymOf(new Date());
  const years = [...new Set([thisYear - 1, thisYear, thisYear + 1].concat(list.map(o => parseInt((o.from || "").slice(0, 4))).filter(Boolean)))].sort();
  const [year, setYear] = useState(thisYear);
  const blank = { name: "", amount: "", from: now, until: "", notes: "" };
  const [form, setForm] = useState(null);
  const [delId, setDelId] = useState(null);
  const t = soTrend(list);
  const yearTotal = list.reduce((s, o) => s + soMonths(o, year) * soAmt(o), 0);
  const soFar = list.reduce((s, o) => s + soMonths(o, year, now) * soAmt(o), 0);
  const inYear = list.filter(o => soMonths(o, year) > 0);
  const needs = list.filter(o => !soAmt(o) || !o.from);
  const rows = list.slice().sort((a, b) => (soActive(b, now) - soActive(a, now)) || a.name.localeCompare(b.name));
  const save = () => {
    const f = { ...form, name: (form.name || "").trim() };
    if (!f.name) return showToast("Enter the person's name", "error");
    if (f.amount !== "" && !(parseFloat(f.amount) >= 0)) return showToast("Enter the amount a month", "error");
    if (f.until && f.from && f.until < f.from) return showToast("'Until' is before 'From'", "error");
    const rec = { ...f, amount: f.amount === "" ? "" : (parseFloat(f.amount) || 0).toFixed(2), id: f.id || uid() };
    upList(f.id ? list.map(o => o.id === f.id ? rec : o) : [...list, rec]);
    setForm(null); showToast(f.id ? "Standing order updated" : "Standing order added");
  };
  const ic = "w-full border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-300";
  const lbl = "block text-xs font-semibold text-slate-600";
  const mon = ym => ym ? new Date(ym + "-15T12:00:00").toLocaleDateString("en-GB", { month: "short", year: "numeric" }) : "";

  return (
    <div className="bg-white rounded-2xl border border-emerald-200 shadow-sm">
      <button onClick={() => setOpen(!open)} className="w-full flex items-center gap-2 p-4 text-left flex-wrap">
        <span className="text-lg">🏦</span>
        <span className="flex-1 min-w-[12rem]">
          <span className="block font-bold text-slate-800 text-sm">Monthly standing orders</span>
          <span className="block text-xs text-slate-500">{t.donors} giving · {gbp0(t.now)} a month · {gbp0(yearTotal)} in {year} <SoTrend t={t} small/></span>
        </span>
        <span className={"text-xs font-bold px-3 py-1.5 rounded-lg " + (open ? "bg-slate-100 text-slate-600" : "bg-indigo-600 text-white")}>{open ? "Hide ▲" : "Show ▼"}</span>
      </button>
      {open && <div className="px-4 pb-4 space-y-3">
        <p className="text-xs text-slate-500">People who give the same amount every month. Each month counts towards that year's yearly budget (Running expenses line) as it comes in. When someone stops, set <b>Until</b> rather than removing them, so past months still count.</p>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">Giving now</div><div className="text-lg font-black text-slate-800">{t.donors}</div></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">A month now</div><div className="text-lg font-black text-emerald-700">{gbp0(t.now)}</div><SoTrend t={t} small/></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">{year} — 12 months</div><div className="text-lg font-black text-slate-800">{gbp0(yearTotal)}</div><div className="text-[11px] text-slate-500">{inYear.length} people</div></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">{year} so far</div><div className="text-lg font-black text-indigo-700">{gbp0(year < thisYear ? yearTotal : year > thisYear ? 0 : soFar)}</div><div className="text-[11px] text-slate-500">to {year === thisYear ? mon(now) : year < thisYear ? "Dec" : "—"}</div></div>
        </div>
        {needs.length > 0 && <div className="text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">{needs.length} {needs.length === 1 ? "person needs" : "people need"} an amount or a start month before they count.</div>}
        <div className="flex items-center gap-2 flex-wrap">
          <select value={year} onChange={e => setYear(parseInt(e.target.value))} className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white">{years.map(y => <option key={y} value={y}>{y}</option>)}</select>
          <span className="flex-1"/>
          {!form && <button onClick={() => setForm(blank)} className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-xl text-xs font-bold">+ Standing order</button>}
        </div>
        {form && (
          <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 grid grid-cols-2 sm:grid-cols-6 gap-2 items-end">
            <label className={lbl + " col-span-2"}>Name *<input value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} className={ic} autoFocus/></label>
            <label className={lbl}>£ a month<input type="number" min="0" step="0.01" value={form.amount} onChange={e => setForm({ ...form, amount: e.target.value })} className={ic}/></label>
            <label className={lbl}>From<input type="month" value={form.from || ""} onChange={e => setForm({ ...form, from: e.target.value })} className={ic}/></label>
            <label className={lbl}>Until (if stopped)<input type="month" value={form.until || ""} onChange={e => setForm({ ...form, until: e.target.value })} className={ic}/></label>
            <label className={lbl}>Notes<input value={form.notes || ""} onChange={e => setForm({ ...form, notes: e.target.value })} className={ic}/></label>
            <div className="col-span-2 sm:col-span-6 flex gap-2">
              <button onClick={save} className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-xs font-bold">{form.id ? "Save changes" : "Add"}</button>
              <button onClick={() => setForm(null)} className="text-xs text-slate-500 px-2">Cancel</button>
            </div>
          </div>)}
        {rows.length === 0 ? <p className="text-sm text-slate-400 py-3 text-center">No standing orders yet.</p> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm min-w-[640px]">
              <thead><tr className="border-b border-slate-200 bg-slate-50 text-xs text-slate-500 uppercase tracking-wider">
                <th className="text-left px-2 py-2">Name</th><th className="text-right px-2">A month</th><th className="text-left px-2">From – until</th>
                <th className="text-right px-2">Months in {year}</th><th className="text-right px-2">{year} total</th><th className="px-2"></th></tr></thead>
              <tbody>
                {rows.map(o => { const n = soMonths(o, year), on = soActive(o, now);
                  return (
                  <tr key={o.id} className={"border-b border-slate-100 " + (on ? "" : "text-slate-400")}>
                    <td className="px-2 py-2"><div className={"font-medium " + (on ? "text-slate-800" : "")}>{o.name}</div>{o.notes && <div className="text-xs text-slate-400">{o.notes}</div>}</td>
                    <td className="px-2 text-right font-semibold">{soAmt(o) ? gbpRate(soAmt(o)) : <span className="text-amber-600 text-xs">amount?</span>}</td>
                    <td className="px-2 whitespace-nowrap">{o.from ? mon(o.from) : <span className="text-amber-600 text-xs">start?</span>}{o.until ? " – " + mon(o.until) : o.from ? " – ongoing" : ""}{!on && o.until && o.until < now && <span className="ml-1 text-[10px] font-bold bg-slate-100 text-slate-500 px-1.5 py-0.5 rounded-full">stopped</span>}</td>
                    <td className="px-2 text-right">{n || "—"}</td>
                    <td className="px-2 text-right font-semibold">{n ? gbp0(n * soAmt(o)) : "—"}</td>
                    <td className="px-2 text-right whitespace-nowrap">
                      {delId === o.id
                        ? <><button onClick={() => { upList(list.filter(x => x.id !== o.id)); setDelId(null); showToast("Removed"); }} className="text-xs bg-red-600 text-white px-2 py-1 rounded">Remove</button> <button onClick={() => setDelId(null)} className="text-xs text-slate-500">Keep</button></>
                        : <><button onClick={() => setForm({ ...blank, ...o })} className="text-xs text-indigo-600 mr-2">Edit</button><button onClick={() => setDelId(o.id)} className="text-xs text-red-500">Remove</button></>}
                    </td>
                  </tr>); })}
              </tbody>
              <tfoot><tr className="bg-slate-50 font-bold">
                <td className="px-2 py-2">{inYear.length} people in {year}</td><td className="px-2 text-right">{gbp0(t.now)}<div className="text-[10px] font-normal text-slate-500">now</div></td><td/>
                <td className="px-2 text-right">{inYear.reduce((s, o) => s + soMonths(o, year), 0)}</td><td className="px-2 text-right">{gbp0(yearTotal)}</td><td/></tr></tfoot>
            </table>
          </div>)}
      </div>}
    </div>
  );
}

