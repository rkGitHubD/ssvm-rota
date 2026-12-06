# Rota Report PDF title: "Sri Siddhi Vinayaka Mandir - Rota Report 6th Dec'26"; the charity number
# (and contact) on the line below in the small grey font.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
old = '''    + "<div><div class='org'>" + esc(config.fullName || config.orgName || "") + "</div>"
    + "<div class='sub'>" + (orgContact(config) ? esc(orgContact(config)) + "<br/>" : "") + (config.charityNo ? "Registered Charity No. <span>" + esc(config.charityNo).split("").join("&#8288;") + "</span> · " : "") + "Rota Report · "
    + new Date(s.date).toLocaleDateString("en-GB", { weekday:"long", day:"numeric", month:"long", year:"numeric" }) + "</div></div>"'''
new = '''    + "<div><div class='org'>" + esc(config.fullName || config.orgName || "") + " - Rota Report " + esc(reportDay(s.date)) + "</div>"
    + "<div class='sub'>" + [config.charityNo ? "Registered Charity No. <span>" + esc(config.charityNo).split("").join("&#8288;") + "</span>" : "",
        orgContact(config) ? esc(orgContact(config)) : ""].filter(Boolean).join(" · ") + "</div></div>"'''
assert s.count(old) == 1; s = s.replace(old, new)
old2 = '''// "SSVM Rota Report 06-12-26" (a file name can't contain "/")'''
assert s.count(old2) == 1
s = s.replace(old2, '''// "6th Dec'26"
const reportDay = date => { const d = String(date || "").slice(0, 10); if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(d)) return "";
  const x = new Date(d + "T12:00:00"), n = x.getDate(), th = n % 10 === 1 && n !== 11 ? "st" : n % 10 === 2 && n !== 12 ? "nd" : n % 10 === 3 && n !== 13 ? "rd" : "th";
  return n + th + " " + x.toLocaleDateString("en-GB", { month: "short" }).slice(0, 3) + "'" + String(x.getFullYear()).slice(2); };
''' + old2)
open(p, "w").write(s)
print("ok")
