#!/usr/bin/env python3
"""Visitor page (QR code): no Feedback screen for visitors and guests."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
def sub(old, new):
    global s
    if s.count(old) != 1: sys.exit("match count %d: %r" % (s.count(old), old[:80]))
    s = s.replace(old, new)
sub('''  const TABS = [["Home", "🏠"], ["Temple Schedule", "🕉️"], ["Services", "🙏"], ["Book Pooja", "🪔"], ["Feedback", "⭐"]];''',
    '''  const TABS = [["Home", "🏠"], ["Temple Schedule", "🕉️"], ["Services", "🙏"], ["Book Pooja", "🪔"]];   // no Feedback for visitors''')
sub('''        {tab === "Feedback"        && <VolunteerFeedback fb={data.fb} specials={data.specials} itineraries={data.itineraries} showToast={showToast}
                                        visitor={{ name: me.registered ? me.name : "", given: me.given || [] }} onGiven={g => setMe({ ...meRef.current, given: g })}/>}
''', '')
P.write_text(s)
print("visitor no-feedback patch applied")
