# Members: editing loads every field (full name, report name, area, city …), the form scrolls into view,
# and on laptops it stays below the app header and scrolls inside itself (Save always reachable).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
sub('''  const edit   = m  => { setFormOpen(true); setEditId(m.id); setForm({name:m.name,email:m.email||"",phone:m.phone||"",pin:"",role:m.role,isAdmin:!!m.isAdmin,notes:cleanNotes(m.notes)}); };''',
    '''  const formRef = useRef(null);
  const [hdr, setHdr] = useState(0);
  useEffect(() => { const f = () => { const h = document.querySelector("header"); setHdr(h && getComputedStyle(h).position === "sticky" ? h.offsetHeight : 0); };
    f(); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, []);
  const edit   = m  => { setFormOpen(true); setEditId(m.id);
    setForm({ ...blank, ...m, name:m.name, email:m.email||"", phone:m.phone||"", pin:"", role:m.role, isAdmin:!!m.isAdmin, notes:cleanNotes(m.notes), fullName:m.fullName||"", reportName:m.reportName||"" });
    setTimeout(() => { const el = formRef.current; if (el) window.scrollTo({ top: Math.max(0, el.getBoundingClientRect().top + window.scrollY - hdr - 12), behavior: "smooth" }); }, 50); };''')
sub('''      <div className="md:col-span-2 order-2">
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 sticky top-4 space-y-3">''',
    '''      <div className="md:col-span-2 order-2" ref={formRef}>
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 md:sticky md:overflow-y-auto space-y-3"
          style={{ top: hdr + 12, maxHeight: typeof window !== "undefined" && window.innerWidth >= 768 ? "calc(100vh - " + (hdr + 24) + "px)" : undefined }}>''')
open(p, "w").write(s)
print("ok")
