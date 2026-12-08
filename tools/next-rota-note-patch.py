# Next Rota card: a reminder line at the end of the card and its WhatsApp message (config.nextRotaNote,
# edited in Settings; blank hides it; never set = the default below).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(o, n):
    global s; assert s.count(o) == 1, (s.count(o), o[:80]); s = s.replace(o, n)
sub('''// ─── Next Rota card: admin Dashboard, and read-only on the Rota Lead's calendar ──''',
'''// ─── Next Rota card: admin Dashboard, and read-only on the Rota Lead's calendar ──
const NEXT_ROTA_NOTE_DEFAULT = "Please buy 2 Chrysanthemum flower bunches";
const nextRotaNote = config => ((config || {}).nextRotaNote === undefined ? NEXT_ROTA_NOTE_DEFAULT : config.nextRotaNote || "").trim();''')
sub('''                  lines.push("");
                  lines.push("🙏 "+config.orgName);
                  var msg = encodeURIComponent(lines.join("\\n"));''', '''                  if (nextRotaNote(config)) { lines.push(""); lines.push("🌼 "+nextRotaNote(config)); }
                  lines.push("");
                  lines.push("🙏 "+config.orgName);
                  var msg = encodeURIComponent(lines.join("\\n"));''')
sub('''                      <WhatsAppIcon className="w-3.5 h-3.5"/>{leadPhone ? "Send to " + (lead || "Rota Lead").split(" ")[0] : "Send"}</button>
                  </div>)}''', '''                      <WhatsAppIcon className="w-3.5 h-3.5"/>{leadPhone ? "Send to " + (lead || "Rota Lead").split(" ")[0] : "Send"}</button>
                  </div>)}
                {nextRotaNote(config) && !closedOn(itineraries, nextDateStr) && (
                  <div className="text-xs md:text-sm font-semibold text-pink-800 bg-pink-50 border border-pink-200 rounded-md px-2 py-1">🌼 {nextRotaNote(config)}</div>)}''')
sub('''            <Field label="Rota Year"         type="number" value={form.year}     onChange={v=>setForm({...form,year:Number(v)})}/>
          </div>''', '''            <Field label="Rota Year"         type="number" value={form.year}     onChange={v=>setForm({...form,year:Number(v)})}/>
          </div>
          <Field label="Reminder at the end of the Next Rota card and its WhatsApp message (blank = none)" value={nextRotaNote(form)} onChange={v=>setForm({...form,nextRotaNote:v})} placeholder="e.g. Please buy 2 Chrysanthemum flower bunches"/>''')
open(p, "w").write(s); print("ok")
