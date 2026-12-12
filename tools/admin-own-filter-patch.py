#!/usr/bin/env python3
"""Rota Calendar: an admin who is also a Rota Lead or Secondary starts on their own name too."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
old = '''    if (!isAdmin && currentUser && members.length > 0) {
      const match = findMember(members, currentUser.memberId) ||
                    members.find(m => m.name.toLowerCase() === (currentUser.name||"").toLowerCase());
      if (match) setPersonFilter(match.id);'''
new = '''    if (currentUser && members.length > 0) {
      const match = findMember(members, currentUser.memberId) ||
                    members.find(m => m.name.toLowerCase() === (currentUser.name||"").toLowerCase());
      // admins start on their own name only when they are on the rota themselves
      if (match && (!isAdmin || match.role === "primary" || match.role === "secondary")) setPersonFilter(match.id);'''
if s.count(old) != 1: sys.exit("match count %d" % s.count(old))
P.write_text(s.replace(old, new))
print("admin own-filter patch applied")
