# Rota Report: phones must not turn the charity number (or other numbers) into blue phone links.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
def sub(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:80]); s = s.replace(old, new)
sub('''<meta name='viewport' content='width=760'/><title>" + esc(reportName(s, config)) + "</title><style>"
    + "html{-webkit-text-size-adjust:100%;-moz-text-size-adjust:100%;text-size-adjust:100%}"''',
'''<meta name='viewport' content='width=760'/><meta name='format-detection' content='telephone=no,date=no,email=no,address=no'/><title>" + esc(reportName(s, config)) + "</title><style>"
    + "html{-webkit-text-size-adjust:100%;-moz-text-size-adjust:100%;text-size-adjust:100%}"
    + "a,a[href],a[x-apple-data-detectors]{color:inherit!important;text-decoration:none!important;pointer-events:none;font:inherit!important}"''')
sub('''(config.charityNo ? "Registered Charity No. " + esc(config.charityNo) + " · " : "")''',
'''(config.charityNo ? "Registered Charity No. <span>" + esc(config.charityNo).split("").join("&#8288;") + "</span> · " : "")''')
open(p, "w").write(s)
print("ok")
