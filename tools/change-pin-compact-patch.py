# Change PIN window on phones: compact and near the top, so the keyboard and
# the browser's toolbar never cover the buttons. The two new-PIN boxes sit
# side by side; the window scrolls inside itself on very short screens.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new):
    global s
    assert s.count(old) == 1, "not found once: " + old[:90]
    s = s.replace(old, new)

sub('''  const ic = "w-full border border-slate-200 rounded-xl px-3 py-2.5 text-base tracking-widest text-center focus:outline-none focus:ring-2 focus:ring-indigo-300";
  return (
    <div className="fixed inset-0 z-[60] bg-black/40 flex items-end sm:items-center justify-center p-3" onClick={onClose}>
      <div className="bg-white text-slate-800 rounded-2xl shadow-2xl w-full max-w-sm p-5 space-y-3" onClick={e => e.stopPropagation()}>
        <div className="flex items-start gap-3">
          <div className="flex-1 min-w-0">
            <h3 className="font-bold text-lg">🔑 Change PIN</h3>''',
'''  const ic = "mt-1 w-full border border-slate-200 rounded-lg px-2 py-2 text-base tracking-widest text-center focus:outline-none focus:ring-2 focus:ring-indigo-300";
  return (
    <div className="fixed inset-0 z-[60] bg-black/40 flex items-start sm:items-center justify-center px-3 pt-16 sm:p-3" onClick={onClose}>
      <div className="bg-white text-slate-800 rounded-2xl shadow-2xl w-full max-w-xs sm:max-w-sm p-4 space-y-2.5 max-h-[calc(100dvh-5rem)] overflow-y-auto" onClick={e => e.stopPropagation()}>
        <div className="flex items-start gap-3">
          <div className="flex-1 min-w-0">
            <h3 className="font-bold text-base">🔑 Change PIN</h3>''')
sub('''        <label className="block text-xs font-semibold text-slate-600">New PIN (4–8 digits)
          <input type="password" inputMode="numeric" autoComplete="new-password" value={pin1} onChange={e => setPin1(digits(e.target.value))} className={ic}/></label>
        <label className="block text-xs font-semibold text-slate-600">New PIN again
          <input type="password" inputMode="numeric" autoComplete="new-password" value={pin2} onChange={e => setPin2(digits(e.target.value))}
            onKeyDown={e => { if (e.key === "Enter") save(); }} className={ic}/></label>''',
'''        <div className="grid grid-cols-2 gap-2">
          <label className="block text-xs font-semibold text-slate-600">New PIN
            <input type="password" inputMode="numeric" autoComplete="new-password" placeholder="4–8 digits" value={pin1} onChange={e => setPin1(digits(e.target.value))} className={ic + " placeholder:tracking-normal placeholder:text-xs"}/></label>
          <label className="block text-xs font-semibold text-slate-600">New PIN again
            <input type="password" inputMode="numeric" autoComplete="new-password" value={pin2} onChange={e => setPin2(digits(e.target.value))}
              onKeyDown={e => { if (e.key === "Enter") save(); }} className={ic}/></label>
        </div>''')
sub('''        {err && <div className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
        <div className="flex gap-2 pt-1">
          <button onClick={onClose} className="flex-1 bg-slate-100 text-slate-600 rounded-xl py-2.5 text-sm font-semibold">Cancel</button>
          <button onClick={save} disabled={busy} className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl py-2.5 text-sm font-bold disabled:opacity-60">{busy ? "Saving…" : "Change PIN"}</button>
        </div>
        <p className="text-[11px] text-slate-400">Your other phones and computers will be signed out.</p>''',
'''        {err && <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{err}</div>}
        <div className="flex gap-2 pt-0.5">
          <button onClick={onClose} className="flex-1 bg-slate-100 text-slate-600 rounded-lg py-2 text-sm font-semibold">Cancel</button>
          <button onClick={save} disabled={busy} className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg py-2 text-sm font-bold disabled:opacity-60">{busy ? "Saving…" : "Change PIN"}</button>
        </div>
        <p className="text-[11px] text-slate-400 leading-snug">Your other phones and computers will be signed out.</p>''')
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
