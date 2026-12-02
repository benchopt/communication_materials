"""Export an SVG for inlining in a page: web font, scoped CSS, responsive size.

    python export_inline.py <in.svg> <out.svg> <root id> [id suffix]
"""
import re
import sys
import xml.dom.minidom

src, out, root = sys.argv[1:4]
SUFFIX = sys.argv[4] if len(sys.argv) > 4 else ""
ROOT = f"#{root}"


def scope_selector(sel):
    sel = sel.strip()
    if sel.startswith("svg"):
        return ROOT + sel[3:]
    return f"{ROOT} {sel}"


def scope(css):
    """Prefix every rule with the root id, recursing into @media blocks."""
    res, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            res.append(css[i:])
            break
        head = css[i:j]
        # find the matching closing brace
        depth, k = 1, j + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        body = css[j + 1:k - 1]
        h = head.strip()
        if h.startswith("@media"):
            res.append(f"{head}{{{scope(body)}}}")
        elif h.startswith("@"):
            res.append(f"{head}{{{body}}}")
        else:
            lead = head[:len(head) - len(head.lstrip())]
            res.append(lead + ", ".join(scope_selector(p) for p in h.split(",")) + f" {{{body}}}")
        i = k
    return "".join(res)


s = open(src).read()
s = re.sub(r"@font-face \{[^}]*\}\n", "", s)
s = re.sub(r"(\d+(?:\.\d+)?px) Plex, sans-serif", r"\1 'IBM Plex Sans', sans-serif", s)
s = s.replace("font-family: Plex", "font-family: 'IBM Plex Sans'")
# inline in a page, the figure takes the page background
s = re.sub(r'<rect class="bg"[^>]*/>', "", s, count=1)
a, b = s.index("<style>") + len("<style>"), s.index("</style>")
s = s[:a] + scope(s[a:b]) + s[b:]
s = re.sub(r'<svg xmlns="http://www.w3.org/2000/svg" viewBox="([^"]+)" width="\d+" height="\d+">',
           rf'<svg xmlns="http://www.w3.org/2000/svg" id="{root}" viewBox="\1" role="img">', s, count=1)
# a suffix keeps ids unique when two variants of a figure share a page
for i in set(re.findall(r'id="([^"]+)"', s)) - {root} if SUFFIX else ():
    s = s.replace(f'id="{i}"', f'id="{i}{SUFFIX}"').replace(f"url(#{i})", f"url(#{i}{SUFFIX})")
assert f'id="{root}"' in s and "fonts/" not in s and " Plex," not in s
open(out, "w").write(s)
xml.dom.minidom.parse(out)
print("exported", len(s))
