# Group WhatsApp message: usual details + a reminder to the Rota Lead (no gothram/nakshatram).
# Sankalpam details go in their own WhatsApp message from the dashboard card, to the Rota Lead.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''                    lines.push("");
                    // Sankalpam: names with gothram and nakshatram (never phone or email)
                    if (sankalpamSp.length) {
                      lines.push("🙏 Sankalpam — "+(lead ? lead+" (Rota Lead)" : "Rota Lead")+", please perform the Sankalpam for:");
                      sankalpamSp.forEach(function(sp){ lines.push("• "+sp.donor+" — "+sankalpamText(sp)); });
                      if (sankalpamSp.length < bookedSponsors.length) lines.push("Please also include the other sponsors' names.");
                    } else lines.push("🙏 "+(lead ? lead : "Rota Lead")+", please include the sponsors' names in the Sankalpam.");
                  }''',
'''                    lines.push("");
                    // Sankalpam details are sent to the Rota Lead separately, never to the group
                    lines.push("🙏 Reminder: "+(lead ? lead+" (Rota Lead)" : "Rota Lead")+", please check today's sponsors and their Sankalpam details"
                      +(sankalpamSp.length ? " — sent to you separately" : "")+", and include them in the Sankalpam.");
                  }''')
sub('''        const prasCollect = prasadhamCollection(r, prasadham);''',
'''        const prasCollect = prasadhamCollection(r, prasadham);
        const leadPhone = r.lead ? waNumber((members.find(m => m.id === r.lead) || {}).phone) : "";
        // The Sankalpam message for the Rota Lead (gothram, nakshatram and family; never phone or email)
        const sankalpamMsg = () => {
          const L = ["🙏 *Sankalpam — " + dateLong + "*"];
          if (poojaTitle) L.push("🕉 " + poojaTitle);
          L.push("", (lead ? lead + ", please" : "Rota Lead, please") + " perform the Sankalpam for today's sponsors:", "");
          bookedSponsors.forEach(sp => {
            L.push("• " + (sp.donor || "—") + " (" + sp.area.replace(/ · service paid$/, "") + ")");
            if (sp.gothram) L.push("   Gothram: " + sp.gothram);
            if (sp.nakshatram) L.push("   Nakshatram: " + sp.nakshatram);
            if (familyText(sp.family)) L.push("   Family: " + familyText(sp.family));
          });
          L.push("", "🙏 " + config.orgName);
          return L.join("\\n"); };''')
sub('''                {sankalpamSp.length > 0 && (
                  <div className="text-[11px] md:text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-md px-2 py-1">
                    🙏 <b>Sankalpam:</b> {sankalpamSp.map(sp => sp.donor + " (" + sankalpamText(sp) + ")").join("; ")}
                  </div>)}''',
'''                {bookedSponsors.length > 0 && (
                  <div className="text-[11px] md:text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-md px-2 py-1 flex items-start gap-2">
                    <span className="flex-1 min-w-0">🙏 <b>Sankalpam:</b> {sankalpamSp.length
                      ? sankalpamSp.map(sp => sp.donor + " (" + sankalpamText(sp) + ")").join("; ")
                      : <span className="text-amber-700">no gothram or family details — sponsors' names only</span>}</span>
                    <button onClick={e => { e.stopPropagation(); window.open("https://wa.me/" + leadPhone + "?text=" + encodeURIComponent(sankalpamMsg()), "_blank"); }}
                      className="flex-shrink-0 bg-[#25D366] hover:bg-[#1EBE5A] text-white rounded-md px-2 py-0.5 font-bold flex items-center gap-1 whitespace-nowrap"
                      title={leadPhone ? "Send the Sankalpam details to " + (lead || "the Rota Lead") + " on WhatsApp" : "Send the Sankalpam details on WhatsApp"}>
                      <WhatsAppIcon className="w-3.5 h-3.5"/>{leadPhone ? "Send to " + (lead || "Rota Lead").split(" ")[0] : "Send"}</button>
                  </div>)}''')
open(p, "w").write(s)
print("ok")
