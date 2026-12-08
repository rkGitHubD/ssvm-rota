# Standing orders box: no year filter; every person shows £ a month and £ a year (12 × monthly), with totals.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''          <span className="block text-xs text-slate-500">{t.donors} giving · {gbp0(t.now)} a month · {gbp0(yearTotal)} in {year} <SoTrend t={t} small/></span>''',
    '''          <span className="block text-xs text-slate-500">{t.donors} giving · {gbp0(t.now)} a month · {gbp0(t.now * 12)} a year <SoTrend t={t} small/></span>''')
sub('''        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">Giving now</div><div className="text-lg font-black text-slate-800">{t.donors}</div></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">A month now</div><div className="text-lg font-black text-emerald-700">{gbp0(t.now)}</div><SoTrend t={t} small/></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">{year} — 12 months</div><div className="text-lg font-black text-slate-800">{gbp0(yearTotal)}</div><div className="text-[11px] text-slate-500">{inYear.length} people</div></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">{year} so far</div><div className="text-lg font-black text-indigo-700">{gbp0(year < thisYear ? yearTotal : year > thisYear ? 0 : soFar)}</div><div className="text-[11px] text-slate-500">to {year === thisYear ? mon(now) : year < thisYear ? "Dec" : "—"}</div></div>
        </div>''', '''        <div className="grid grid-cols-3 gap-2">
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">Giving now</div><div className="text-lg font-black text-slate-800">{t.donors}</div></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">A month</div><div className="text-lg font-black text-emerald-700">{gbp0(t.now)}</div><SoTrend t={t} small/></div>
          <div className="bg-slate-50 rounded-xl p-3"><div className="text-xs text-slate-500">A year</div><div className="text-lg font-black text-indigo-700">{gbp0(t.now * 12)}</div><div className="text-[11px] text-slate-500">12 × monthly</div></div>
        </div>''')
sub('''          <select value={year} onChange={e => setYear(parseInt(e.target.value))} className="border border-slate-200 rounded-lg px-2 py-1.5 text-sm bg-white">{years.map(y => <option key={y} value={y}>{y}</option>)}</select>
          <span className="flex-1"/>''', '''          <span className="flex-1"/>''')
sub('''                <th className="text-left px-2 py-2">Name</th><th className="text-right px-2">A month</th><th className="text-left px-2">From – until</th>
                <th className="text-right px-2">Months in {year}</th><th className="text-right px-2">{year} total</th><th className="px-2"></th></tr></thead>''',
'''                <th className="text-left px-2 py-2">Name</th><th className="text-right px-2">A month</th><th className="text-right px-2">A year</th><th className="text-left px-2">From – until</th><th className="px-2"></th></tr></thead>''')
sub('''                {rows.map(o => { const n = soMonths(o, year), on = soActive(o, now);''', '''                {rows.map(o => { const on = soActive(o, now);''')
sub('''                    <td className="px-2 text-right font-semibold">{soAmt(o) ? gbpRate(soAmt(o)) : <span className="text-amber-600 text-xs">amount?</span>}</td>''',
    '''                    <td className="px-2 text-right font-semibold">{soAmt(o) ? gbpRate(soAmt(o)) : <span className="text-amber-600 text-xs">amount?</span>}</td>
                    <td className="px-2 text-right font-semibold text-indigo-700">{soAmt(o) ? gbp0(soAmt(o) * 12) : "—"}</td>''')
sub('''                    <td className="px-2 text-right">{n || "—"}</td>
                    <td className="px-2 text-right font-semibold">{n ? gbp0(n * soAmt(o)) : "—"}</td>
''', '')
sub('''                <td className="px-2 py-2">{inYear.length} people in {year}</td><td className="px-2 text-right">{gbp0(t.now)}<div className="text-[10px] font-normal text-slate-500">now</div></td><td/>
                <td className="px-2 text-right">{inYear.reduce((s, o) => s + soMonths(o, year), 0)}</td><td className="px-2 text-right">{gbp0(yearTotal)}</td><td/></tr></tfoot>''',
'''                <td className="px-2 py-2">{t.donors} giving now</td><td className="px-2 text-right">{gbp0(t.now)}</td><td className="px-2 text-right text-indigo-700">{gbp0(t.now * 12)}</td><td/><td/></tr></tfoot>''')
open(p, "w").write(s); print("ok")
