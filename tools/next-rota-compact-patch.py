# Dashboard "Next Rota" card: compact on phones — smaller date box and text, details as a
# tight label/value list, sponsors as text, order of service on one line.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
a = s.index('''            <div className={`px-4 md:px-6 py-4 md:py-5 flex items-center gap-3 md:gap-5 ${isThisWeek?"bg-indigo-50 bg-opacity-50":""}`}>''')
b = s.index('''              <span className="text-slate-300 text-xl flex-shrink-0">›</span>''', a)
new = '''            <div className={`px-3 md:px-6 py-3 md:py-5 flex items-start md:items-center gap-2.5 md:gap-5 ${isThisWeek?"bg-indigo-50 bg-opacity-50":""}`}>
              <div className={`flex-shrink-0 w-11 md:w-16 rounded-xl md:rounded-2xl py-1.5 md:py-3 text-center ${isThisWeek?"bg-indigo-600":"bg-slate-100"}`}>
                <div className={`text-lg md:text-2xl font-black leading-none ${isThisWeek?"text-white":"text-slate-700"}`}>{d.getDate()}</div>
                <div className={`text-[10px] md:text-xs font-semibold mt-0.5 ${isThisWeek?"text-indigo-200":"text-slate-400"}`}>{d.toLocaleDateString("en-GB",{month:"short"})}</div>
                <div className={`text-[10px] md:text-xs font-medium ${isThisWeek?"text-indigo-200":"text-slate-400"}`}>{d.toLocaleDateString("en-GB",{weekday:"short"})}</div>
              </div>
              <div className="flex-1 min-w-0 space-y-1 md:space-y-2">
                <div className="flex items-center gap-1.5 flex-wrap">
                  <span className="font-bold text-slate-800 text-sm md:text-base leading-tight">{poojaTitle ? "🕉 " + poojaTitle : next.label.replace(/^Week \\d+ — /, "Weekly Pooja · ")}</span>
                  {isThisWeek && <span className="text-[10px] md:text-xs bg-indigo-600 text-white px-1.5 md:px-2 py-0.5 rounded-full font-bold">This week</span>}
                  {closedOn(itineraries, nextDateStr) ? <span className="text-[10px] md:text-xs bg-red-600 text-white px-1.5 md:px-2 py-0.5 rounded-full font-bold">🚫 Temple closed</span>
                    : !lead && <span className="text-[10px] md:text-xs bg-red-100 text-red-600 px-1.5 md:px-2 py-0.5 rounded-full font-semibold">⚠ No lead</span>}
                </div>
                {!closedOn(itineraries, nextDateStr) && timeText && (
                  <div className="flex items-center gap-x-2 gap-y-0.5 flex-wrap text-xs md:text-sm">
                    {timeChanged
                      ? <span className="bg-amber-100 border border-amber-300 text-amber-900 rounded-md px-1.5 py-px font-bold">⏰ New time: {timeText} <span className="font-normal">(usually {fmt12(usualStart)})</span></span>
                      : <span className="text-slate-600">🕐 {timeText}</span>}
                    <span className="text-slate-400 text-[11px] md:text-xs truncate">📍 {config.location}</span>
                  </div>)}
                {poojaItems.length > 0 && (
                  <div className="text-[11px] md:text-xs text-orange-800 bg-orange-50 border border-orange-200 rounded-md px-2 py-1 truncate md:whitespace-normal" title={poojaItems.map(x => (x.time ? fmt12(x.time) + " " : "") + x.name).join(" · ")}>
                    <b>Order:</b> {poojaItems.map(x => (x.time ? fmt12(x.time) + " " : "") + x.name).join(" · ")}
                  </div>)}
                {draftIt && (
                  <div className="text-[11px] md:text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-md px-2 py-1">
                    📝 “{draftIt.title}” is a <b>draft</b> — publish it in Admin → 🕉️ Event Schedule.
                  </div>)}
                <div className="grid grid-cols-[auto,1fr] md:flex md:flex-wrap gap-x-2 md:gap-x-6 gap-y-0.5 md:gap-y-1.5 text-xs md:text-sm items-baseline">
                  {[
                    ["🎯", "Lead", "Rota Lead", lead ? <span className="font-semibold text-emerald-700">{lead}</span>
                      : closedOn(itineraries, nextDateStr) ? <span className="text-slate-400">Not needed — temple closed</span>
                      : <span className="font-semibold text-red-400">Not assigned</span>],
                    ["🟣", "Secondary", "Secondary", secondaryNames.length > 0 ? <span className="font-semibold text-violet-700">{secondaryNames.join(", ")}</span> : <span className="text-slate-400">None assigned</span>],
                    ["🤝", "Sponsors", "Sponsors", bookedSponsors.length > 0
                      ? <span className="text-emerald-800">{bookedSponsors.map((sp,i) => <span key={i}>{i ? ", " : ""}<b>{sp.donor}</b> <span className="text-emerald-600">({sp.area.replace(/ · service paid$/,"")})</span></span>)}</span>
                      : <span className="text-slate-400">None booked</span>],
                    priestName && ["🔔", "Priest", "Priest", <span className="font-semibold text-indigo-700">{priestName}</span>],
                    prasadhamProvider && ["🍛", "Prasadham", "Prasadham", <span className="font-semibold text-amber-700">{prasadhamProvider}</span>],
                    itemsBy && ["🛍", "Pooja items", "Pooja items collection", <span className="font-semibold text-slate-700">{itemsBy}</span>],
                    prasCollect && ["📦", "Collection", "Prasadham collection", <span className="font-semibold text-slate-700">{prasCollect}</span>],
                  ].filter(Boolean).map(([ic, short, long, val]) => (
                    <React.Fragment key={long}>
                      <span className="text-slate-400 text-[11px] md:text-xs font-medium whitespace-nowrap md:hidden">{ic} {short}</span>
                      <span className="min-w-0 md:hidden">{val}</span>
                      <span className="hidden md:flex items-center gap-2"><span className="text-slate-400 text-xs font-medium">{ic} {long}</span>{val}</span>
                    </React.Fragment>))}
                </div>
                {sankalpamSp.length > 0 && (
                  <div className="text-[11px] md:text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-md px-2 py-1">
                    🙏 <b>Sankalpam:</b> {sankalpamSp.map(sp => sp.donor + " (" + sankalpamText(sp) + ")").join("; ")}
                  </div>)}
              </div>
'''
s = s[:a] + new + s[b:]
s = s.replace('''              <span className="text-slate-300 text-xl flex-shrink-0">›</span>
            </div>
          </div>
        );
      })()}''', '''              <span className="hidden md:inline text-slate-300 text-xl flex-shrink-0">›</span>
            </div>
          </div>
        );
      })()}''', 1)
for o, n in [('            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between gap-2">\n              <h2 className="font-semibold text-slate-800 text-base">📅 Next Rota</h2>', '            <div className="px-3 md:px-6 py-2 md:py-4 border-b border-slate-100 flex items-center justify-between gap-2">\n              <h2 className="font-semibold text-slate-800 text-sm md:text-base">📅 Next Rota</h2>'), ('<WhatsAppIcon className="w-5 h-5"/>\n                </button>\n                <button onClick={e=>{e.stopPropagation();setTab("Rota Calendar");}} className="text-xs text-indigo-600 border border-indigo-200 bg-indigo-50 px-3 py-1.5 rounded-lg hover:bg-indigo-100 font-medium">View Calendar →</button>', '<WhatsAppIcon className="w-4 h-4 md:w-5 md:h-5"/>\n                </button>\n                <button onClick={e=>{e.stopPropagation();setTab("Rota Calendar");}} className="text-[11px] md:text-xs text-indigo-600 border border-indigo-200 bg-indigo-50 px-2 md:px-3 py-1 md:py-1.5 rounded-lg hover:bg-indigo-100 font-medium">Calendar →</button>')]:
    assert s.count(o) == 1; s = s.replace(o, n)
open(p, "w").write(s)
print("ok")
