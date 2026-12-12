#!/usr/bin/env python3
"""Rota Leads see and answer requests only for their own rota days (the database enforces it too)."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
def sub(old, new):
    global s
    if s.count(old) != 1: sys.exit("match count %d: %r" % (s.count(old), old[:80]))
    s = s.replace(old, new)

# A rota day belongs to the lead on it (or one of its leads)
sub('''function RequestsInbox(''', '''function isOwnRotaDay(r, memberId) {
  return !!(r && memberId && (r.lead === memberId || (r.primary || []).includes(memberId)));
}
function RequestsInbox(''')
sub('''  const allRequests = [];
  Object.entries(rotas).forEach(([slotKey, r]) => {
    (r.slotRequests||[]).forEach(req => {''', '''  const allRequests = [];
  Object.entries(rotas).forEach(([slotKey, r]) => {
    if (!isAdmin && !isOwnRotaDay(r, currentUser && currentUser.memberId)) return;   // Rota Leads: only their own days
    (r.slotRequests||[]).forEach(req => {''')
# The Requests badge for a Rota Lead counts only their own days
sub('''  const totalPendingRequests = Object.values(rotas).reduce((s,r) =>
    s + (r.slotRequests||[]).filter(x=>x.status==="pending").length''', '''  const totalPendingRequests = Object.values(rotas).filter(r => isAdmin || isOwnRotaDay(r, currentUser && currentUser.memberId)).reduce((s,r) =>
    s + (r.slotRequests||[]).filter(x=>x.status==="pending").length''')
P.write_text(s)
print("rota own-days patch applied")
