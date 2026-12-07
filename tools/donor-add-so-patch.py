# Donor editor: "＋ Add a standing order" — attach any standing order to this donor (its bank name is kept
# as their other name, so it ticks against them); a separate donor entry under that name is merged in and
# removed. Each linked standing order has ✕ to unlink it again.
import os
def run(p):
    s = open(p).read()
    def sub(old, new):
        nonlocal s
        assert s.count(old) == 1, (p, old[:80]); s = s.replace(old, new)
    sub('''  standingOrders.forEach(o => note(so, o.name, o.contact, { text:''', '''  standingOrders.forEach(o => note(so, o.name, o.contact, { id: o.id, name: o.name, text:''')
    sub('''  const linkLoose = (l, id) => {''', '''  // attach a standing order to the donor being edited; a separate donor entry under its name is merged in
  const addSo = oid => { const o = standingOrders.find(x => x.id === oid), me = donors.find(x => x.id === form.id); if (!o || !me) return;
    const same = n => donorKeyOf(n) === donorKeyOf(o.name);
    const other = donors.find(d => d.id !== me.id && [d.name].concat(d.aka || []).some(same));
    if (other && isMember(other)) return showToast(o.name + " is the member " + other.name + " — open them instead", "error");
    const rec = { ...me };
    if (other) Object.keys(other).forEach(k => { const v = rec[k]; if (v === undefined || v === "" || (Array.isArray(v) && !v.length)) rec[k] = other[k]; });
    rec.aka = [...new Set((me.aka || []).concat(o.name, other ? [other.name].concat(other.aka || []) : []))].filter(n => donorKeyOf(n) !== donorKeyOf(me.name));
    if (!rec.aka.length) delete rec.aka;
    upDonors(donors.filter(d => !other || d.id !== other.id).map(d => d.id === me.id ? rec : d));
    setForm(f => ({ ...f, aka: rec.aka || [] }));
    showToast("Standing order " + o.name + " added to " + me.name + (other ? " · separate entry removed" : "")); };
  const unlinkSo = name => { const me = donors.find(x => x.id === form.id); if (!me) return;
    const aka = (me.aka || []).filter(n => donorKeyOf(n) !== donorKeyOf(name));
    upDonors(donors.map(d => d.id === me.id ? { ...d, aka } : d)); setForm(f => ({ ...f, aka })); showToast(name + " unlinked from " + me.name); };
  const linkLoose = (l, id) => {''')
    sub('''            {(so[keyOf(form)] || []).map((x, i) => <div key={"o" + i} className={x.on ? "" : "text-slate-400"}>🏦 Standing order · {x.text}</div>)}''',
        '''            {(so[keyOf(form)] || []).map((x, i) => <div key={"o" + i} className={"flex items-center gap-1 " + (x.on ? "" : "text-slate-400")}>
              <span className="flex-1 min-w-0">🏦 Standing order{donorKeyOf(x.name) !== donorKeyOf(form.name) ? " (" + x.name + ")" : ""} · {x.text}</span>
              {donorKeyOf(x.name) !== donorKeyOf(form.name) && <button onClick={() => unlinkSo(x.name)} className="text-red-400 hover:text-red-600 px-1" title="Not this donor's standing order">✕</button>}</div>)}''')
    sub('''        {delId ? (''', '''        {form.id && !String(form.id).startsWith("m:") && standingOrders.length > 0 && (
          <select value="" onChange={e => addSo(e.target.value)} className="w-full border border-emerald-200 rounded-lg px-2 py-1.5 text-xs bg-white text-emerald-800 font-semibold">
            <option value="">＋ Add a standing order to {form.name}…</option>
            {standingOrders.filter(o => !(so[keyOf(form)] || []).some(x => x.id === o.id)).slice().sort((a, b) => a.name.localeCompare(b.name))
              .map(o => <option key={o.id} value={o.id}>{o.name}{soAmt(o) ? " · " + gbpRate(soAmt(o)) + " a month" : ""}{find(o.name, o.contact) ? " (now on " + find(o.name, o.contact).name + ")" : ""}</option>)}
          </select>)}
        {delId ? (''')
    open(p, "w").write(s)
for p in ["Index.html", os.path.join(os.path.dirname(os.path.abspath(__file__)), "donor-master.jsx")]: run(p)
print("ok")
