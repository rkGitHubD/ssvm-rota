# Sponsorship form on phones: no outer card (sections use the full width), tighter section padding,
# and fields that shrink to their cell (iPhone date / select pickers otherwise run past the box edge).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''      {/* New sponsorship */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 space-y-3">''',
'''      {/* New sponsorship */}
      <div className="sm:bg-white sm:rounded-2xl sm:border sm:border-slate-200 sm:shadow-sm sm:p-4 space-y-3">''')
sub('''  const grid = "p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-4 gap-y-3";''',
    '''  const grid = "p-3 sm:p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-4 gap-y-3 min-w-0";''')
sub('''  const head = (n, t, extra) => <div className="flex items-center gap-2 px-4 py-2.5 border-b''',
    '''  const head = (n, t, extra) => <div className="flex items-center gap-2 px-3 sm:px-4 py-2.5 border-b''')
sub('''      <div className="flex items-center gap-2 px-4 py-2.5 border-b border-slate-100 bg-slate-50 rounded-t-xl">
        <span className="w-5 h-5 rounded-full bg-indigo-600 text-white text-[11px] font-bold flex items-center justify-center">3</span>''',
'''      <div className="flex items-center gap-2 px-3 sm:px-4 py-2.5 border-b border-slate-100 bg-slate-50 rounded-t-xl">
        <span className="w-5 h-5 rounded-full bg-indigo-600 text-white text-[11px] font-bold flex items-center justify-center">3</span>''')
sub('''      <div className="p-4 grid grid-cols-1 lg:grid-cols-2 gap-x-4 gap-y-3">
        <div>
          <div className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wide">Paid by *</div>''',
'''      <div className="p-3 sm:p-4 grid grid-cols-1 lg:grid-cols-2 gap-x-4 gap-y-3 min-w-0">
        <div className="min-w-0">
          <div className="block text-[11px] font-semibold text-slate-500 uppercase tracking-wide">Paid by *</div>''')
sub('''className={"flex-1 px-3 py-1.5 text-sm font-semibold " + (i ?''', '''className={"flex-1 min-w-0 px-1 sm:px-3 py-1.5 text-sm font-semibold whitespace-nowrap " + (i ?''')
sub('''            <input type="date" value={oneDate} onChange={e=>setOneDate(e.target.value)} className={icRow}/>''',
    '''            <input type="date" value={oneDate} onChange={e=>setOneDate(e.target.value)} className={icRow + " flex-1 sm:flex-none min-w-0"}/>''')
i = s.index("<style>") + len("<style>")
assert s[:i].count("\n") < 20
s = s[:i] + '''
  label > input, label > select, label > textarea { min-width: 0; max-width: 100%; }
  input[type="date"], input[type="time"], input[type="month"] { min-width: 0; max-width: 100%; -webkit-appearance: none; appearance: none; min-height: 2.15rem; text-align: left; }
  input[type="date"]::-webkit-date-and-time-value { text-align: left; }''' + s[i:]
open(p, "w").write(s); print("ok")
