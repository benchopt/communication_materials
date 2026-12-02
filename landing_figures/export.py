import re
import sys
import xml.dom.minidom
src, out = sys.argv[1:3]
s = open(src).read()
s = re.sub(r"@font-face \{[^}]*\}\n", "", s)
s = s.replace("<style>\n", "<style>\n@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&amp;display=swap');\n", 1)
s = re.sub(r"(\d+(?:\.\d+)?px) Plex, sans-serif", r"\1 'IBM Plex Sans', sans-serif", s)
assert "fonts/" not in s and " Plex," not in s
open(out, "w").write(s)
xml.dom.minidom.parse(out)
print("exported", len(s))
