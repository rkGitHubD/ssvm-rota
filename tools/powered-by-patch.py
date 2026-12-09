import re
p = "Index.html"; s = open(p).read()
def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# constant next to the idle constants
sub("const ADMIN_IDLE_MS", 'const POWERED_BY = "Powered by Ramkey Solutions Ltd, U.K.";\nconst ADMIN_IDLE_MS')

# app pages: footer under main content (pb-24 already clears the mobile nav)
sub("""      </main>

      {/* ── Mobile bottom nav — hidden on desktop ── */}""",
"""      </main>
      <footer className="text-center text-[11px] text-slate-400 py-4">{POWERED_BY}</footer>

      {/* ── Mobile bottom nav — hidden on desktop ── */}""")

# login / welcome screen
sub("""            )}
          </div>
        )}

      </div>
    </div>
  );
}""", """            )}
          </div>
        )}

      </div>
      <div className="mt-6 text-center text-[11px] text-indigo-200/70">{POWERED_BY}</div>
    </div>
  );
}""")

# printed lists and rota schedule: centre of the page footer
sub("""h += "<div class='foot'><span>Printed " + new Date().toLocaleDateString("en-GB", { day:"numeric", month:"short", year:"numeric" }) + "</span><span>Page " """,
    """h += "<div class='foot'><span>Printed " + new Date().toLocaleDateString("en-GB", { day:"numeric", month:"short", year:"numeric" }) + "</span><span>" + POWERED_BY + "</span><span>Page " """, 2)

# rota report: small line under the signature row
sub("""+ new Date().toLocaleString("en-GB", { day:"numeric", month:"short", year:"numeric", hour:"2-digit", minute:"2-digit" }) + "</div></div></div>";

  h += "</div>";""", """+ new Date().toLocaleString("en-GB", { day:"numeric", month:"short", year:"numeric", hour:"2-digit", minute:"2-digit" }) + "</div></div></div>"
    + "<div style='text-align:center;font-size:9px;color:#64748b;margin-top:6px'>" + POWERED_BY + "</div>";

  h += "</div>";""")
open(p, "w").write(s); print("ok")
