#!/usr/bin/env python3
"""Next Rota WhatsApp message: leave out the location (everyone in the group knows where the temple is)."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
for old, new in [
    ('lines.push("⏰ NEW TIME: "+timeText+" (usually "+usualText+") · "+config.location);',
     'lines.push("⏰ NEW TIME: "+timeText+" (usually "+usualText+")");'),
    ('else lines.push("🕐 "+timeText+" · "+config.location);', 'else lines.push("🕐 "+timeText);')]:
    if s.count(old) != 1: sys.exit("match count %d: %s" % (s.count(old), old[:60]))
    s = s.replace(old, new)
P.write_text(s)
print("WhatsApp no-location patch applied")
