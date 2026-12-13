#!/usr/bin/env python3
"""Next Rota card + its WhatsApp message: HELP WANTED when the rota day is within a week and has
no Rota Lead or no Secondary (e.g. a last-minute drop-out with no time to swap)."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
def rep(old, new):
    global s
    if s.count(old) != 1: sys.exit("match count %d for: %s" % (s.count(old), old[:70]))
    s = s.replace(old, new)
# 1. work out who is needed
rep('''        const dateLong = d.toLocaleDateString("en-GB",{weekday:"long",day:"numeric",month:"long",year:"numeric"});
''', '''        const dateLong = d.toLocaleDateString("en-GB",{weekday:"long",day:"numeric",month:"long",year:"numeric"});
        // HELP WANTED: within a week, temple open, and no Rota Lead or no Secondary (last-minute drop-out)
        const needed = (isThisWeek && !closedOn(itineraries, nextDateStr))
          ? [!lead && "a Rota Lead", secondaryNames.length === 0 && "a Secondary volunteer"].filter(Boolean) : [];
        const dayShort = d.toLocaleDateString("en-GB",{weekday:"long",day:"numeric",month:"short"});
        const helpText = needed.length ? "We need " + needed.join(" and ") + " for " + dayShort + ". Can you step in? Please reply here 🙏" : "";
''')
# 2. WhatsApp message: banner after the time/events, and "Needed" in the role lines
rep('''                  } else if (poojaTitle) lines.push("🕉 "+poojaTitle);
                  lines.push("");
                  if (lead)              lines.push("🎯 Rota Lead: "+lead);
                  if (secondaryNames.length>0) lines.push("🟣 Secondary: "+secondaryNames.join(", "));''',
'''                  } else if (poojaTitle) lines.push("🕉 "+poojaTitle);
                  if (helpText) { lines.push(""); lines.push("🆘 *HELP WANTED* — "+helpText); }
                  lines.push("");
                  if (lead)              lines.push("🎯 Rota Lead: "+lead);
                  else if (needed.length) lines.push("🎯 Rota Lead: ⚠ Needed");
                  if (secondaryNames.length>0) lines.push("🟣 Secondary: "+secondaryNames.join(", "));
                  else if (needed.length) lines.push("🟣 Secondary: ⚠ Needed");''')
# 3. the card: a red banner under the date, time and events
rep('''                    📝 “{draftIt.title}” is a <b>draft</b> — publish it in Admin → 🕉️ Event Schedule.
                  </div>)}
''', '''                    📝 “{draftIt.title}” is a <b>draft</b> — publish it in Admin → 🕉️ Event Schedule.
                  </div>)}
                {helpText && (
                  <div className="text-xs md:text-sm text-red-800 bg-red-50 border-2 border-red-300 rounded-lg px-2.5 py-1.5">
                    🆘 <b>HELP WANTED</b> — {helpText.replace(/ Please reply here 🙏$/, "")} <span className="text-red-600">Tap WhatsApp to ask the group.</span>
                  </div>)}
''')
P.write_text(s)
print("help-wanted patch applied")
