#!/usr/bin/env python3
"""Your details: phone is optional; the window opens only while full name or email is missing."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
def sub(old, new):
    global s
    if s.count(old) != 1: sys.exit("match count %d: %r" % (s.count(old), old[:80]))
    s = s.replace(old, new)
sub('''    if (f.phone.replace(/\\D/g, "").length < 10) return setErr("Please enter your phone number");
''', '')
sub('''Phone *<input type="tel"''', '''Phone (optional)<input type="tel"''')
sub('''(!(meRec.fullName || "").trim() || !(meRec.email || "").trim() || !(meRec.phone || "").trim())''',
    '''(!(meRec.fullName || "").trim() || !(meRec.email || "").trim())''')
P.write_text(s)
print("phone optional patch applied")
