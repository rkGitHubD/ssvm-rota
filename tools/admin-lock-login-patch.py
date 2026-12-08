# Admin chosen at sign-in: no auto-lock. The 2-minute lock applies only when Admin is opened from Rota only (🔐 + PIN).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''  const lastAct = useRef(Date.now());''', '''  const lastAct = useRef(Date.now());
  const [adminTimed, setAdminTimed] = useState(false);       // Admin opened from Rota only: locks after 2 minutes idle''')
sub('''  const openAdmin = () => { lastAct.current = Date.now(); setUserRole("admin");''', '''  const openAdmin = timed => { lastAct.current = Date.now(); setAdminTimed(!!timed); setUserRole("admin");''')
sub('''    if (!adminAllowed || userRole !== "admin") return;''', '''    if (!adminAllowed || userRole !== "admin" || !adminTimed) return;''')
sub('''  }, [adminAllowed, userRole]);''', '''  }, [adminAllowed, userRole, adminTimed]);''')
sub('''onOk={() => { openAdmin(); showToast("🔐 Admin open — locks after 2 minutes without use"); }}''', '''onOk={() => { openAdmin(true); showToast("🔐 Admin open — locks after 2 minutes without use"); }}''')
sub('''if (m === "admin") openAdmin(); }}/>}''', '''if (m === "admin") openAdmin(false); }}/>}''')
sub('''"Everything, including Finance. Locks itself after 2 minutes without use."''', '''"Everything, including Finance. Use 🔒 Rota only to lock it."''')
open(p, "w").write(s); print("ok")
