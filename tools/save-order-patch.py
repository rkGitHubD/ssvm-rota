# Saves of the same data set reach the server in the order they were made
# (a quick "type title, then Publish" could otherwise land out of order and
# leave an older, unpublished copy on the server). Feedback form titles save
# when you leave the box, not on every keystroke.
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p, encoding="utf-8").read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, "expected %d: %s" % (count, old[:90])
    s = s.replace(old, new)
sub('''  set: async (key, value) => {
    if (!isConfigured()) { LS.set(key, value); return; }
    if (!DB.token) return;
    DB.pending++; DB.writes++;
    try {
      const res = await DB.rpc("rota_save", { p_token: DB.token, p_key: key, p_value: value });
      if (res.error) { console.error("DB.set error:", key, res.error); if (DB.onError) DB.onError(res.error); }
    } catch(e) { console.error("DB.set failed:", e); if (DB.onError) DB.onError(e.message); }
    finally { DB.pending--; }
  },''', '''  // Saves of one key go out one after another, so the last change made is the one kept
  queue: {},
  set: (key, value) => {
    if (!isConfigured()) { LS.set(key, value); return Promise.resolve(); }
    if (!DB.token) return Promise.resolve();
    DB.pending++; DB.writes++;
    const run = async () => {
      try {
        const res = await DB.rpc("rota_save", { p_token: DB.token, p_key: key, p_value: value });
        if (res.error) { console.error("DB.set error:", key, res.error); if (DB.onError) DB.onError(res.error); }
      } catch(e) { console.error("DB.set failed:", e); if (DB.onError) DB.onError(e.message); }
      finally { DB.pending--; }
    };
    const next = (DB.queue[key] || Promise.resolve()).then(run);
    DB.queue[key] = next;
    return next;
  },''')
# feedback title: save on leaving the box
old = '''          <label className="block text-xs font-semibold text-slate-500">Title
            <input value={ed.title} onChange={e => saveForm(ed.id, { title: e.target.value })} className={ic + " w-full mt-1"}/></label>'''
new = '''          <label className="block text-xs font-semibold text-slate-500">Title
            <input key={ed.id} defaultValue={ed.title} onBlur={e => { const t = e.target.value.trim(); if (t && t !== ed.title) saveForm(ed.id, { title: t }, "Title saved"); }}
              onKeyDown={e => { if (e.key === "Enter") e.target.blur(); }} className={ic + " w-full mt-1"}/></label>'''
sub(old, new)
fj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.jsx")
t = open(fj, encoding="utf-8").read(); assert t.count(old) == 1; open(fj, "w", encoding="utf-8").write(t.replace(old, new))
open(p, "w", encoding="utf-8").write(s)
print("patched", p)
