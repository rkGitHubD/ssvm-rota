# iPhone Safari: keep the app at 100% width.
# Safari ignores body{overflow-x:hidden} unless html has it too, and then shows a too-wide page zoomed out.
# No sideways scrolling or text inflation; fields, pictures and long words never wider than the screen.
# (Phone fields are already 16px, so tapping one does not zoom.)
import sys
p = sys.argv[1] if len(sys.argv) > 1 else "Index.html"
s = open(p).read()
i = s.index("<style>") + len("<style>"); assert s[:i].count("\n") < 20
css = '''
  html { -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
  html, body { max-width: 100%; overflow-x: hidden; }
  #root { overflow-x: clip; }
  body { overflow-wrap: break-word; }
  img, svg, video, canvas { max-width: 100%; }
  input, select, textarea { max-width: 100%; }'''
assert "#root { overflow-x: clip; }" not in s
s = s[:i] + css + s[i:]
open(p, "w").write(s); print("ok")
