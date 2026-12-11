#!/usr/bin/env python3
"""Sign-in screen: show only the release number, not "Powered by …"."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent.parent / "Index.html"
s = P.read_text()
old = """          </div>
        )}

      </div>
      <div className="mt-6 text-center text-[11px] text-indigo-200/70">{POWERED_BY} · {RELEASE_TEXT}</div>"""
if s.count(old) != 1: sys.exit("match count %d" % s.count(old))
s = s.replace(old, old.replace("{POWERED_BY} · {RELEASE_TEXT}", "{RELEASE_TEXT}"))
P.write_text(s)
print("sign-in footer patched")
