# An open Rota Sheet follows changes saved from another device (phone ↔ laptop), instead of
# keeping the copy it opened with (and overwriting the other device's entries on the next edit).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''function RotaSheetMobile(''', '''// The stored part of a sheet (sponsors and prasadham are filled in from the plan when shown)
const sheetKeyOf = x => { if (!x) return ""; const { sponsors, prasadhamProvider, ...rest } = x; return JSON.stringify(rest); };
// Take in a newer copy of the open sheet saved elsewhere; ignore our own saves coming back
function useFollowSheet(sheet, s, setS) {
  const own = useRef(sheetKeyOf(sheet));
  useEffect(() => {
    const k = sheetKeyOf(sheet);
    if (!sheet || k === own.current) return;
    own.current = k;
    if (k !== sheetKeyOf(s)) setS(sheet);
  }, [sheet]);
  return updated => { own.current = sheetKeyOf(updated); };
}
function RotaSheetMobile(''')
sub('''  const [s, setS] = React.useState(sheet);
  const isClosed = s.status === "closed";

  const up = function(patch) {
    var updated = Object.assign({}, s, patch);
    setS(updated); upSheet(updated);
  };''', '''  const [s, setS] = React.useState(sheet);
  const isClosed = s.status === "closed";
  const markOwn = useFollowSheet(sheet, s, setS);

  const up = function(patch) {
    var updated = Object.assign({}, s, patch);
    markOwn(updated); setS(updated); upSheet(updated);
  };''')
sub('''  // Keep local in sync if sheet changes externally
  const up = (patch) => {
    const updated = {...s, ...patch};
    setS(updated);
    upSheet(updated);
  };''', '''  // Keep local in sync if sheet changes externally (another device)
  const markOwn = useFollowSheet(sheet, s, setS);
  const up = (patch) => {
    const updated = {...s, ...patch};
    markOwn(updated);
    setS(updated);
    upSheet(updated);
  };''')
open(p, "w").write(s)
print("ok")
