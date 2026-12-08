# Rota Leads may delete only open Rota Reports they started or lead; a closed report only by an admin.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''                  {(isAdmin || (currentUser && currentUser.memberId && s.createdById === currentUser.memberId || s.rotaLead === currentUser.name)) && (''',
    '''                  {(isAdmin || (s.status !== "closed" && currentUser && (currentUser.memberId && s.createdById === currentUser.memberId || s.rotaLead === currentUser.name))) && (''')
open(p, "w").write(s); print("ok")
