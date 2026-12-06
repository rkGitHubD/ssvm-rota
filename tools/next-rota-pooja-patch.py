# Dashboard "Next Rota": show that day's pooja schedule (title, time change, order of service),
# Sankalpam details for the Rota Lead; WhatsApp message starts with the rota date in bold only.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)

sub('''          return pr ? pr.name : "";
        })();
        return (
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden cursor-pointer hover:border-indigo-200 transition-colors"''',
'''          return pr ? pr.name : "";
        })();
        // That day's pooja schedule (published), or a draft one waiting to be published
        const dayIt = itineraryOn(itineraries, nextDateStr);
        const poojaIt = dayIt && !isClosure(dayIt) ? dayIt : null;
        const draftIt = dayIt ? null : itineraries.find(x => x.date === nextDateStr && !x.published && !isClosure(x)) || null;
        const specialNames = allSlots.filter(s => s.isSpecial && ymdOf(s.date) === nextDateStr).map(s => s.label || s.tag).filter(Boolean);
        const poojaTitle = (poojaIt && poojaIt.title) || specialNames[0] || "";
        const usualStart = config.startTime || "";
        const startT = (poojaIt && (poojaIt.time || ((poojaIt.items || []).find(x => x.time) || {}).time)) || usualStart;
        const endT = addHours(startT, config.duration);
        const timeText = startT ? fmt12(startT) + (endT ? "–" + fmt12(endT) : "") : "";
        const timeChanged = !!(startT && usualStart && fmt12(startT) !== fmt12(usualStart));
        const poojaItems = poojaIt ? (poojaIt.items || []).filter(x => x.name) : [];
        const sankalpamSp = bookedSponsors.filter(sp => sankalpamText(sp));
        const dateLong = d.toLocaleDateString("en-GB",{weekday:"long",day:"numeric",month:"long",year:"numeric"});
        return (
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden cursor-pointer hover:border-indigo-200 transition-colors"''')

sub('''                  var lines = [];
                  lines.push("📅 *"+next.label+"*");
                  lines.push("🗓 "+new Date(next.date).toLocaleDateString("en-GB",{weekday:"long",day:"numeric",month:"long",year:"numeric"}));
                  lines.push("🕐 "+config.startTime+" ("+config.duration+"h) · "+config.location);
                  lines.push("");
                  if (lead)              lines.push("🎯 *Rota Lead:* "+lead);
                  if (secondaryNames.length>0) lines.push("🟣 *Secondary:* "+secondaryNames.join(", "));
                  if (priestName)        lines.push("🔔 *Priest:* "+priestName);
                  if (prasadhamProvider) lines.push("🍛 *Prasadham:* "+prasadhamProvider);
                  if (bookedSponsors.length>0) {
                    // Sankalpam: names with gothram and nakshatram (never phone or email)
                    lines.push("");
                    lines.push("🤝 *Sponsors — for the Sankalpam*");
                    bookedSponsors.forEach(function(sp){ var g = sankalpamText(sp); lines.push("• "+(sp.donor||"—")+" — "+sp.area.replace(/ · service paid$/,"")+(g ? "\\n   "+g : "")); });
                    lines.push("");
                    lines.push("🙏 "+(lead ? "*"+lead+"*, please" : "Rota Lead, please")+" include these names"+(bookedSponsors.some(function(sp){return sankalpamText(sp);}) ? ", their gothram and nakshatram" : "")+" in the Sankalpam.");
                  }
                  lines.push("");
                  lines.push("🙏 *"+config.orgName+"*");''',
'''                  var lines = [];
                  lines.push("📅 *"+dateLong+"*");
                  if (poojaTitle) lines.push("🕉 "+poojaTitle);
                  if (closedOn(itineraries, nextDateStr)) lines.push("🚫 Temple closed"+(dayIt.title ? " — "+dayIt.title : ""));
                  else if (timeChanged) lines.push("⏰ NEW TIME: "+timeText+" (usually "+fmt12(usualStart)+") · "+config.location);
                  else lines.push("🕐 "+timeText+" · "+config.location);
                  if (poojaItems.length) {
                    lines.push("");
                    lines.push("📋 Order of service");
                    poojaItems.forEach(function(x){ lines.push("• "+(x.time ? fmt12(x.time)+" " : "")+x.name); });
                  }
                  lines.push("");
                  if (lead)              lines.push("🎯 Rota Lead: "+lead);
                  if (secondaryNames.length>0) lines.push("🟣 Secondary: "+secondaryNames.join(", "));
                  if (priestName)        lines.push("🔔 Priest: "+priestName);
                  if (prasadhamProvider) lines.push("🍛 Prasadham: "+prasadhamProvider);
                  if (bookedSponsors.length>0) {
                    lines.push("");
                    lines.push("🤝 Sponsors");
                    bookedSponsors.forEach(function(sp){ lines.push("• "+(sp.donor||"—")+" — "+sp.area.replace(/ · service paid$/,"")); });
                    lines.push("");
                    // Sankalpam: names with gothram and nakshatram (never phone or email)
                    if (sankalpamSp.length) {
                      lines.push("🙏 Sankalpam — "+(lead ? lead+" (Rota Lead)" : "Rota Lead")+", please perform the Sankalpam for:");
                      sankalpamSp.forEach(function(sp){ lines.push("• "+sp.donor+" — "+sankalpamText(sp)); });
                      if (sankalpamSp.length < bookedSponsors.length) lines.push("Please also include the other sponsors' names.");
                    } else lines.push("🙏 "+(lead ? lead : "Rota Lead")+", please include the sponsors' names in the Sankalpam.");
                  }
                  lines.push("");
                  lines.push("🙏 "+config.orgName);''')

sub('''                  <span className="font-bold text-slate-800">{next.isSpecial?"⭐ ":""}{next.label}</span>''',
'''                  <span className="font-bold text-slate-800">{poojaTitle ? "🕉 " + poojaTitle : next.label.replace(/^Week \\d+ — /, "Weekly Pooja · ")}</span>''')

sub('''                    : !lead && <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full font-semibold">⚠ No lead</span>}
                </div>''',
'''                    : !lead && <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full font-semibold">⚠ No lead</span>}
                </div>
                {!closedOn(itineraries, nextDateStr) && timeText && (
                  <div className="flex items-center gap-2 flex-wrap text-sm">
                    {timeChanged
                      ? <span className="bg-amber-100 border border-amber-300 text-amber-900 rounded-lg px-2 py-0.5 font-bold">⏰ New time: {timeText} <span className="font-normal">(usually {fmt12(usualStart)})</span></span>
                      : <span className="text-slate-600">🕐 {timeText}</span>}
                    <span className="text-slate-400 text-xs">📍 {config.location}</span>
                  </div>)}
                {poojaItems.length > 0 && (
                  <div className="text-xs text-orange-800 bg-orange-50 border border-orange-200 rounded-lg px-3 py-1.5">
                    <b>Order of service:</b> {poojaItems.map(x => (x.time ? fmt12(x.time) + " " : "") + x.name).join(" · ")}
                  </div>)}
                {draftIt && (
                  <div className="text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-1.5">
                    📝 The pooja schedule “{draftIt.title}” for this day is still a <b>draft</b> — publish it (Admin → 🕉️ Event Schedule) to show its time here and to members.
                  </div>)}''')

sub('''                      : <span className="text-slate-400 text-xs">None booked</span>}
                  </div>''',
'''                      : <span className="text-slate-400 text-xs">None booked</span>}
                  </div>
                  {sankalpamSp.length > 0 && (
                    <div className="w-full text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-lg px-3 py-1.5">
                      🙏 <b>Sankalpam for the Rota Lead:</b> {sankalpamSp.map(sp => sp.donor + " (" + sankalpamText(sp) + ")").join("; ")}
                    </div>)}''')
sub('{nextOccasion.time ? " " + nextOccasion.time : ""}</span>', '{nextOccasion.time ? " · " + fmt12(nextOccasion.time) : ""}</span>')
open(p, "w").write(s)
print("ok")
