#!/usr/bin/env python3
"""Next Rota WhatsApp message: say "Sponsors: None booked" when no sponsor is booked (as the card does)."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
old = '''                      +(sankalpamSp.length ? " — sent to you separately" : "")+", and include them in the Sankalpam.");
                  }
'''
new = '''                      +(sankalpamSp.length ? " — sent to you separately" : "")+", and include them in the Sankalpam.");
                  } else if (!closedOn(itineraries, nextDateStr)) {
                    lines.push("");
                    lines.push("🤝 Sponsors: None booked yet");
                  }
'''
if s.count(old) != 1: sys.exit("match count %d" % s.count(old))
P.write_text(s.replace(old, new))
print("WhatsApp sponsors-none patch applied")
