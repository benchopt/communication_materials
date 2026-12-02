import base64
import re
import numpy as np

W, H = 1200, 600
out = []
add = out.append
INK, MUTED = "#1f2328", "#6b7078"
GOALS = [("Research", "Create a new method or", "answer a research question", "#e8601a", "#fff3ea"),
         ("Competition", "Evaluate the methods", "submitted by participants", "#0b7a3e", "#eaf5ee"),
         ("Reference benchmark", "A consolidated view of a field,", "across many test cases", "#2a5caa", "#ecf1fa")]
OUTS = ["Paper results", "Reusable results", "Leaderboard", "Live results site"]
OUT_TAGS = [("figures, interactive", "report, parquet files"), ("build the next method,", "add data, vary params"),
            ("rank submissions on", "one shared score"), ("track new trends", "as the field moves")]
LINKS = {0: [0, 1], 1: [2, 1], 2: [3, 2, 1]}

def gear_path(cx, cy, r, n=8):
    t = np.linspace(0, 2 * np.pi, 240)
    rr = r * (0.78 + 0.22 * (np.clip(np.sin(n * t) * 3, -1, 1) + 1) / 2)
    return "M" + " L".join(f"{cx + a * np.cos(b):.1f},{cy + a * np.sin(b):.1f}" for a, b in zip(rr, t)) + "Z"

def gear(cx, cy, r, c, hole):
    add(f'<path d="{gear_path(cx, cy, r)}" fill="{c}"/>')
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{.42 * r:.1f}" fill="{hole}"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{.24 * r:.1f}" fill="{c}"/>')

def cylinder(cx, cy, w, h, c):
    e = w * .3
    add(f'<path d="M{cx - w / 2:.1f},{cy - h / 2:.1f} v{h:.1f} a{w / 2:.1f},{e / 2:.1f} 0 0 0 {w:.1f},0 v{-h:.1f}Z" fill="{c}"/>')
    for k in (1, 2, 3):
        yy = cy - h / 2 + k * h / 4
        add(f'<path d="M{cx - w / 2:.1f},{yy:.1f} a{w / 2:.1f},{e / 2:.1f} 0 0 0 {w:.1f},0" fill="none" stroke="#fff" stroke-width="1.4"/>')
    add(f'<ellipse cx="{cx:.1f}" cy="{cy - h / 2:.1f}" rx="{w / 2:.1f}" ry="{e / 2:.1f}" fill="{c}" stroke="#fff" stroke-width="1.4"/>')

def objective(cx, cy, s):
    for k, c in enumerate(["#fdc89a", "#f9a05a", "#ef6c1a", "#a83c06"]):
        f = 1 - .24 * k
        x, y = cx + .4 * k * s, cy + .3 * k * s
        add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{2.6 * s * f:.1f}" ry="{1.7 * s * f:.1f}" transform="rotate(35 {x:.1f} {y:.1f})" fill="{c}"/>')

def box(x, y, w, h, stroke, fill, sw=3, r=18, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

def text(x, y, s, cls, anchor="start"):
    add(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{s}</text>')

# ---- helpers for this layout
def person(cx, cy, c, sc=1.0):
    add(f'<circle cx="{cx:.1f}" cy="{cy - 6 * sc:.1f}" r="{4.6 * sc:.1f}" fill="{c}"/>')
    add(f'<path d="M{cx - 8 * sc:.1f},{cy + 7 * sc:.1f} a{8 * sc:.1f},{8 * sc:.1f} 0 0 1 {16 * sc:.1f},0 z" fill="{c}"/>')

def lock(cx, cy, c, sc=1.0):
    add(f'<path d="M{cx - 4.5 * sc:.1f},{cy - 2 * sc:.1f} v{-3 * sc:.1f} a{4.5 * sc:.1f},{4.5 * sc:.1f} 0 0 1 {9 * sc:.1f},0 v{3 * sc:.1f}" fill="none" stroke="{c}" stroke-width="{2 * sc:.1f}"/>')
    add(f'<rect x="{cx - 7 * sc:.1f}" y="{cy - 2 * sc:.1f}" width="{14 * sc:.1f}" height="{10 * sc:.1f}" rx="{2 * sc:.1f}" fill="{c}"/>')

def g_open(cls):
    add(f'<g class="{cls}">')

def g_close():
    add("</g>")

def rel(*gs):
    return "dim " + " ".join(f"rel{g}" for g in gs)

MX, MY, MW, MH = 360, 30, 530, 540
OX, OW, OH = 972, 206, 84
oy = [54 + 126 * k for k in range(4)]
gy = [50, 230, 410]
crowds = [[(0, 0, 1.0)],
          [(-13, 2, .8), (0, -2, .9), (13, 2, .8)],
          [(-20, 3, .7), (-10, -2, .75), (0, 3, .7), (10, -2, .75), (20, 3, .7)]]

import os
V = os.environ.get("V") == "1"  # vertical layout for phones
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if V:
    # ---- goals in a row, each with a straight arrow into the benchmark
    VGX = [108, 290, 472]
    for g, ((t, l1, l2, c, f), cx) in enumerate(zip(GOALS, VGX)):
        add(f'<g id="goal{g}" class="{rel(g)} goal">')
        box(cx - 88, 20, 176, 124, c, f)
        for dx, dy, sc in crowds[g]:
            person(cx + dx, 50 + dy, c, sc)
        words = t.split(" ")
        lines = [t] if len(words) == 1 else [words[0], " ".join(words[1:])]
        for k, line in enumerate(lines):
            text(cx, (98 if len(lines) == 1 else 88) + 24 * k, line, "gt", "middle")
        g_close()
        g_open(rel(g))
        add(f'<path d="M{cx},146 L{cx},186" fill="none" stroke="{c}" stroke-width="2.6" marker-end="url(#m{g})"/>')
        g_close()


else:
    # ---- goals, with their people
    for g, ((t, l1, l2, c, f), y) in enumerate(zip(GOALS, gy)):
        add(f'<g id="goal{g}" class="{rel(g)} goal">')
        box(24, y, 268, 140, c, f)
        text(46, y + 66, t, "gt")
        text(46, y + 96, l1, "gl"); text(46, y + 119, l2, "gl")
        for dx, dy, sc in crowds[g]:
            person(54 + dx - crowds[g][0][0], y + 30 + dy, c, sc)
        g_close()

    # ---- colored arrows into the middle, spread on its edge
    entry = [MY + 200, MY + 270, MY + 340]
    for g, y in enumerate(gy):
        c = GOALS[g][3]
        g_open(rel(g))
        add(f'<path d="M292,{y + 70} C322,{y + 70} 318,{entry[g]} {MX - 20},{entry[g]} L{MX - 4},{entry[g]}" fill="none" stroke="{c}" '
            f'stroke-width="2.6" marker-end="url(#m{g})"/>')
        g_close()


# ---- middle: a benchopt benchmark
if V:
    add('<g transform="translate(-335,160)">')
box(MX, MY, MW, MH, INK, "#fafaf8", sw=3, r=22)
for cls, f in [("logo", "black"), ("logo-dark", "white")]:
    b64 = base64.b64encode(open(f"../sharedimages/svg/benchopt_logo_{f}_path.svg", "rb").read()).decode()
    add(f'<image class="{cls}" x="519" y="{MY + 14}" width="90" height="55" href="data:image/svg+xml;base64,{b64}"/>')
text(617, MY + 50, "benchmark", "mt")
WB = "../benchmark_workflow/write_benchmark.html"
# each column links to the doc of its component
def col_open(href, tip, title, x, hit):
    add(f'<a href="{href}" target="_top" class="hot"><title>{tip}</title>')
    add(f'<rect x="{hit[0]}" y="108" width="{hit[1]}" height="{hit[2]}" rx="10" class="hit"/>')
    text(x, 128, title, "ml", "middle")
# data: solid + public "+" slot
col_open(WB + "#datasets", "Write a Dataset", "Data", 437, (384, 106, 192))
box(392, 146, 90, 92, INK, "#ffffff", sw=2.2, r=14)
for k, c in enumerate(["#8496bb", "#2a5caa", "#0f2a5a"]):
    cylinder(412 + 25 * k, 184, 20, 22, c)
text(437, 225, "real · simulated", "cap3", "middle")
box(407, 250, 60, 40, MUTED, "none", sw=2, r=12, dash="6 5")
text(437, 279, "+", "plus", "middle")
add("</a>")
# evaluation: icon + metric list
col_open(WB + "#objective", "Write the Objective", "Evaluation", 625, (548, 154, 208))
box(556, 146, 138, 162, INK, "#ffffff", sw=2.2, r=14)
# score chart in plum, a hue apart from the blue data and the green methods
for k, (h, c) in enumerate(zip([24, 40, 52, 34], ["#e3c4ef", "#c48ddd", "#9b4fc0", "#6e2a8f"])):
    add(f'<rect x="{588 + 20 * k}" y="{222 - h}" width="14" height="{h}" rx="2" fill="{c}"/>')
add(f'<line x1="580" y1="223" x2="670" y2="223" stroke="{INK}" stroke-width="1.6"/>')
ACC = "#9b4fc0"
# metrics: gauge
gx, gy_ = 586, 257
add(f'<path d="M{gx - 11},{gy_ + 5} A11,11 0 0 1 {gx + 11},{gy_ + 5}" fill="none" stroke="{ACC}" stroke-width="2.6" stroke-linecap="round"/>')
add(f'<line x1="{gx}" y1="{gy_ + 5}" x2="{gx + 6}" y2="{gy_ - 3}" stroke="{ACC}" stroke-width="2.6" stroke-linecap="round"/>')
add(f'<circle cx="{gx}" cy="{gy_ + 5}" r="2.5" fill="{ACC}"/>')
text(606, 264, "metrics", "mm2")
# timing: stopwatch
tx_, ty_ = 586, 288
add(f'<circle cx="{tx_}" cy="{ty_}" r="9.5" fill="none" stroke="{ACC}" stroke-width="2.6"/>')
add(f'<line x1="{tx_}" y1="{ty_ - 14}" x2="{tx_}" y2="{ty_ - 9.5}" stroke="{ACC}" stroke-width="2.8" stroke-linecap="round"/>')
add(f'<line x1="{tx_ - 3.5}" y1="{ty_ - 14}" x2="{tx_ + 3.5}" y2="{ty_ - 14}" stroke="{ACC}" stroke-width="2.6" stroke-linecap="round"/>')
add(f'<line x1="{tx_}" y1="{ty_}" x2="{tx_ + 5}" y2="{ty_ - 5}" stroke="{ACC}" stroke-width="2.4" stroke-linecap="round"/>')
text(606, 294, "timing", "mm2")
add("</a>")
# methods: open slot
col_open(WB + "#solvers", "Write a Solver", "Methods", 812, (759, 106, 208))
box(767, 146, 90, 162, MUTED, "none", sw=2, r=14, dash="6 5")
gear(793, 180, 13, "#7fbfa0", "#fafaf8"); gear(831, 180, 13, "#3a9a68", "#fafaf8")
gear(793, 218, 13, "#0b6b37", "#fafaf8")
add('<circle cx="831" cy="218" r="12.5" fill="none" stroke="#6b7078" stroke-width="1.8" stroke-dasharray="4 3.5"/>')
text(831, 225.5, "+", "pluss", "middle")
# language logos (simplified)
text(812, 262, "in many", "cap2", "middle"); text(812, 276, "languages", "cap2", "middle")
px_, py_ = 788, 292
add(f'<rect x="{px_ - 8}" y="{py_ - 8}" width="10" height="10" rx="3" fill="#3572a5"/><rect x="{px_ - 2}" y="{py_ - 2}" width="10" height="10" rx="3" fill="#f2c94c"/>')
add(f'<circle cx="{px_ - 5}" cy="{py_ - 5}" r="1.3" fill="#fff"/><circle cx="{px_ + 5}" cy="{py_ + 5}" r="1.3" fill="#fff"/>')
rx_ = 812
add(f'<ellipse cx="{rx_}" cy="{py_ - 1}" rx="10" ry="6.5" fill="none" stroke="#9ea3ad" stroke-width="2.6"/>')
add(f'<text x="{rx_ + 2}" y="{py_ + 5}" text-anchor="middle" style="font: 700 14px Plex, sans-serif; fill: #2268bd">R</text>')
jx_ = 837
for dx, dy, c in [(-4.5, 3, "#cb3c33"), (0, -4.5, "#389826"), (4.5, 3, "#9558b2")]:
    add(f'<circle cx="{jx_ + dx}" cy="{py_ + dy}" r="3.4" fill="{c}"/>')
add("</a>")
LINKS_DOC = [("Dataset.get_data() → Objective.set_data()", WB + "#datasets", "M484,192 L552,192", (518, 182, "data")),
             ("Objective.get_objective() → Solver.set_objective()", WB + "#objective", "M696,186 L763,186", (729, 176, "task")),
             ("Solver.get_result() → Objective.evaluate_result()", WB + "#solvers", "M763,230 L698,230", (729, 252, "result"))]
for tip, href, d, (lx, ly, lab) in LINKS_DOC:
    add(f'<a href="{href}" target="_top" class="hot"><title>{tip}</title>')
    add(f'<path d="{d}" stroke="transparent" stroke-width="18" fill="none"/>')
    add(f'<path d="{d}" class="ln" marker-end="url(#mk)"/>')
    text(lx, ly, lab, "ll", "middle")
    add("</a>")

# private zone
add('<g id="private">')
add(f'<line x1="{MX + 24}" y1="326" x2="{MX + MW - 24}" y2="326" class="pline"/>')
text(MX + 30, 347, "PRIVATE", "pt")
box(397, 355, 80, 50, "#8a8f98", "none", sw=1.8, r=12, dash="5 4")
cylinder(426, 382, 18, 15, "#8496bb"); lock(452, 382, "#6b7078", .85)
box(772, 355, 80, 50, "#8a8f98", "none", sw=1.8, r=12, dash="5 4")
gear(800, 380, 12, "#7fbfa0", "#fafaf8"); lock(828, 382, "#6b7078", .85)
text(625, 385, "hidden test data, private methods", "ll", "middle")
add("</g>")

# toolbox
add(f'<line x1="{MX + 30}" y1="430" x2="{MX + MW - 30}" y2="430" stroke="#dcdcd6" stroke-width="1.5"/>')
text(MX + 30, 454, "TOOLBOX", "tb")
tools = ["seeded", "parallel, SLURM", "cached", "tested", "profiled", "agent skills"]
tx = [MX + 62, MX + 146, MX + 232, MX + 306, MX + 384, MX + 466]
TY = 498
def ic_seed(x, y):
    add(f'<rect x="{x - 11}" y="{y - 11}" width="22" height="22" rx="5" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    for dx, dy in [(-5, -5), (5, 5), (0, 0), (5, -5), (-5, 5)]:
        add(f'<circle cx="{x + dx}" cy="{y + dy}" r="1.8" fill="{INK}"/>')
def ic_par(x, y):
    for k in range(3):
        add(f'<rect x="{x - 13}" y="{y - 11 + 8 * k}" width="26" height="6" rx="2" fill="none" stroke="{INK}" stroke-width="1.8"/>')
def ic_cache(x, y):
    add(f'<path d="M{x + 10},{y - 4} A11,11 0 1 0 {x + 9},{y + 6}" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    add(f'<path d="M{x + 12},{y - 12} L{x + 11},{y - 3} L{x + 3},{y - 5}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>')
def ic_test(x, y):
    add(f'<circle cx="{x}" cy="{y}" r="11" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    add(f'<path d="M{x - 5},{y} L{x - 1},{y + 4} L{x + 6},{y - 4}" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
def ic_agent(x, y):
    add(f'<rect x="{x - 13}" y="{y - 10}" width="26" height="20" rx="4" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    add(f'<path d="M{x - 7},{y - 3} L{x - 3},{y} L{x - 7},{y + 3}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>')
    add(f'<line x1="{x}" y1="{y + 4}" x2="{x + 6}" y2="{y + 4}" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>')
def ic_prof(x, y):
    for k, (w, dx) in enumerate([(26, 0), (18, -4), (10, -6), (6, 2)]):
        add(f'<rect x="{x - 13 + (26 - w) / 2 + dx}" y="{y + 7 - 6 * k}" width="{w}" height="5" rx="1.2" fill="none" stroke="{INK}" stroke-width="1.6"/>')
UG, BW = "../user_guide/", "../benchmark_workflow/"
TOOL_DOC = [(UG + "controlling_randomness.html", "Control randomness with seeds"),
            (UG + "distributed_run.html", "Run in parallel, locally or on SLURM"),
            (BW + "run_benchmark.html#run-caching", "Cache results and skip recomputation"),
            (BW + "test_benchmark.html", "Test every dataset, solver and objective"),
            (UG + "CLI_ref.html#cmdoption-benchopt-run-profile", "Profile solvers line by line"),
            (UG + "agent_skills.html", "Teach your coding agent to use benchopt")]
for x, lab, ic, (href, tip) in zip(tx, tools, [ic_seed, ic_par, ic_cache, ic_test, ic_prof, ic_agent], TOOL_DOC):
    add(f'<a href="{href}" target="_top" class="hot"><title>{tip}</title>')
    add(f'<rect x="{x - 44}" y="{TY - 22}" width="88" height="66" rx="10" class="hit"/>')
    add('<g class="ticon">'); ic(x, TY); add('</g>')
    text(x, TY + 34, lab, "tl", "middle")
    add("</a>")

if V:
    add("</g>")

# ---- outputs: icons, and curved arrows fanning from ports near the middle of the edge
def ic_paper(x, y):
    add(f'<path d="M{x - 12},{y - 15} h17 l7,7 v23 h-24 z" fill="#fff" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>')
    for k, h in enumerate([6, 11, 8]):
        add(f'<rect x="{x - 7 + 5.5 * k}" y="{y + 8 - h}" width="4" height="{h}" fill="#7b4fb3"/>')
def ic_reuse(x, y):
    for cx_, cy_ in [(x - 7, y - 11), (x + 7, y - 11), (x, y + 12)]:
        add(f'<circle cx="{cx_}" cy="{cy_}" r="3.6" fill="none" stroke="{INK}" stroke-width="1.8"/>')
    add(f'<path d="M{x - 7},{y - 7} v4 q0,5 7,5 q7,0 7,-5 v-4 M{x},{y + 2} v6" fill="none" stroke="{INK}" stroke-width="1.8"/>')
def ic_podium(x, y):
    for dx, h, n in [(-9, 13, "2"), (0, 20, "1"), (9, 9, "3")]:
        add(f'<rect x="{x + dx - 4.5}" y="{y + 12 - h}" width="9" height="{h}" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
    add(f'<path d="M{x - 4},{y - 14} l4,-4 l4,4" fill="none" stroke="#e8a317" stroke-width="2"/>')
def ic_site(x, y):
    add(f'<rect x="{x - 15}" y="{y - 12}" width="30" height="24" rx="3" fill="#fff" stroke="{INK}" stroke-width="1.8"/>')
    add(f'<line x1="{x - 15}" y1="{y - 6}" x2="{x + 15}" y2="{y - 6}" stroke="{INK}" stroke-width="1.5"/>')
    add(f'<path d="M{x - 11},{y + 8} C{x - 5},{y - 3} {x},{y + 4} {x + 11},{y - 3}" fill="none" stroke="#0e9aa7" stroke-width="1.8"/>')
ICONS = [ic_paper, ic_reuse, ic_podium, ic_site]
MR = BW + "manage_benchmark_results.html"
OUT_DOC = [(UG + "add_custom_plot.html", "Make custom plots and interactive reports for your paper"),
           (MR, "Collect, merge and reuse the results"),
           ("https://github.com/benchopt/template_codabench", "Run a competition on Codabench"),
           (MR + "#publish-benchmark-results", "Publish results online")]

if V:
    producers = {o: [g for g in range(3) if o in LINKS[g]] for o in range(4)}
    # outputs in a 2 x 2 grid below the benchmark; hovering a use dims the others
    for x_ in [155, 425]:
        add(f'<path d="M290,732 C290,756 {x_},742 {x_},766 L{x_},776" fill="none" stroke="#a3a7ae" stroke-width="2.6" marker-end="url(#mg)"/>')
    VOW = 260
    for o, s_ in enumerate(OUTS):
        # titles only, in a larger font; the captions stay in the wide figure
        x, y = 25 + 270 * (o % 2), 780 + 76 * (o // 2)
        g_open(rel(*producers[o]))
        add(f'<a href="{OUT_DOC[o][0]}" target="_top" class="hot"><title>{OUT_DOC[o][1]}</title>')
        box(x, y, VOW, 64, "#3b4150", "#ffffff", sw=2, r=14)
        ICONS[o](x + 34, y + 32)
        text(x + 64, y + 39, s_, "gt")
        add("</a>")
        g_close()
    W, H = 580, 936
else:
    producers = {o: [g for g in range(3) if o in LINKS[g]] for o in range(4)}
    port = [MY + MH / 2 - 75 + 50 * o for o in range(4)]
    for o, (s_, y) in enumerate(zip(OUTS, oy)):
        gs = producers[o]
        g_open(rel(*gs))
        add(f'<a href="{OUT_DOC[o][0]}" target="_top" class="hot"><title>{OUT_DOC[o][1]}</title>')
        box(OX, y, OW, OH, "#3b4150", "#ffffff", sw=2, r=14)
        ICONS[o](OX + 32, y + OH / 2)
        text(OX + 58, y + 30, s_, "ot")
        text(OX + 58, y + 51, OUT_TAGS[o][0], "otl"); text(OX + 58, y + 67, OUT_TAGS[o][1], "otl")
        add("</a>")
        yc = y + OH / 2
        for k, g in enumerate(gs):
            off = (k - (len(gs) - 1) / 2) * 7
            y0, y1 = port[o] + off, yc + off * 1.4
            add(f'<path d="M{MX + MW},{y0:.1f} C{MX + MW + 45},{y0:.1f} {OX - 55},{y1:.1f} {OX - 20},{y1:.1f} L{OX - 4},{y1:.1f}" fill="none" '
                f'stroke="{GOALS[g][3]}" stroke-width="2.6" marker-end="url(#m{g})" class="{rel(g)}"/>')
        g_close()

OUT_SVG = "standalone/overview_v.svg" if V else "standalone/overview.svg"

DARK = {"#ffffff": "#20242c", "#fff": "#20242c", "#fafaf8": "#1b1f27", "#1f2328": "#e6e8ec", "#3b4150": "#c3c8d0",
        "#6b7078": "#9aa1ab", "#5b616b": "#a7adb6", "#8a8f98": "#7d848f", "#a3a7ae": "#6f7680", "#dcdcd6": "#353a45",
        "#fff3ea": "#33241a", "#eaf5ee": "#18291f", "#ecf1fa": "#1b2436", "#e8601a": "#f07d3e", "#0b7a3e": "#3db36f",
        "#2a5caa": "#5b8fe6", "#0f2a5a": "#2d56a0", "#0b6b37": "#2e9a5c"}
# Outlines stay a mid grey in dark mode so the boxes do not outshine the rest
DARK_STROKE = {"#1f2328": "#8b929d", "#3b4150": "#7d848f"}
TEXT_DARK = {".gt, .mt, .ml, .ot": "#e6e8ec", ".gl, .mm2, .tl, .mm": "#c3c8d0", ".cap": "#a7adb6",
             ".ll, .plus, .strip, .pluss, .cap2, .cap3, .tb, .otl": "#9aa1ab", ".pt": "#7d848f"}

def dark_rules(p):
    r = [f'{p} .bg {{ fill: transparent; }}', f'{p} .ln {{ stroke: #aab0ba; }}', f'{p} .pline {{ stroke: #7d848f; }}']
    for a, b in DARK.items():
        r.append(f'{p} [fill="{a}"] {{ fill: {b}; }} {p} [stroke="{a}"] {{ stroke: {DARK_STROKE.get(a, b)}; }}')
    for sel, c in TEXT_DARK.items():
        r.append(", ".join(f"{p} {x.strip()}" for x in sel.split(",")) + f" {{ fill: {c}; }}")
    # toolbox icons and labels stay bright, unlike the softened box outlines
    r.append(f'{p} .ticon [stroke="#1f2328"] {{ stroke: #d5d9df; }} {p} .ticon [fill="#1f2328"] {{ fill: #d5d9df; }}')
    r.append(f'{p} .tl {{ fill: #d5d9df; }}')
    return "\n".join(r)

DARK_CSS = (dark_rules('svg[data-theme="dark"]') + "\n@media (prefers-color-scheme: dark) {\n"
            + dark_rules('svg:not([data-theme="light"])') + "\n}")
DARK_CSS_RAW = DARK_CSS
# Dark mode swaps in a logo with light lettering and the black O kept
DARK_CSS_RAW += ('\n.logo-dark { display: none; }'
                 '\nsvg[data-theme="dark"] .logo { display: none; } svg[data-theme="dark"] .logo-dark { display: inline; }'
                 '\n@media (prefers-color-scheme: dark) { svg:not([data-theme="light"]) .logo { display: none; }'
                 ' svg:not([data-theme="light"]) .logo-dark { display: inline; } }')
HOT = "#7a68c8"
DARK_CSS_RAW += ("\n.hot {{ cursor: pointer; }} .hit {{ fill: transparent; transition: fill .15s; }}"
                 "\n.hot:hover .hit {{ fill: #7a68c81a; }}"
                 f"\n.hot:hover [stroke=\"#1f2328\"], svg .hot:hover [stroke=\"#1f2328\"] {{{{ stroke: {HOT}; }}}}"
                 f"\nsvg .hot:hover [fill=\"#1f2328\"] {{{{ fill: {HOT}; }}}} svg .hot:hover .ln {{{{ stroke: {HOT}; }}}}"
                 f"\nsvg .hot:hover text {{{{ fill: {HOT}; text-decoration: underline; }}}}"
                 "\n#mkh path {{ fill: #7a68c8; }}").replace("{{", "{").replace("}}", "}")
DARK_CSS_RAW += ("\nsvg:has(#goal1:hover) .pline, svg[data-focus=\"1\"] .pline { stroke: #0b7a3e; }"
                 "\nsvg[data-theme=\"dark\"]:has(#goal1:hover) .pline, svg[data-theme=\"dark\"][data-focus=\"1\"] .pline { stroke: #3db36f; }"
                 "\nsvg[data-theme=\"dark\"]:has(#goal1:hover) .pt, svg[data-theme=\"dark\"][data-focus=\"1\"] .pt { fill: #3db36f; }")

markers = "".join(
    f'<marker id="m{g}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{GOALS[g][3]}"/></marker>' for g in range(3))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
<style>
@font-face {{ font-family: Plex; src: url(../fonts/IBMPlexSans-600.ttf); font-weight: 600; }}
@font-face {{ font-family: Plex; src: url(../fonts/IBMPlexSans-500.ttf); font-weight: 500; }}
@font-face {{ font-family: Plex; src: url(../fonts/IBMPlexSans-400.ttf); font-weight: 400; }}
.gt {{ font: 600 21px Plex, sans-serif; fill: {INK}; }}
.gl {{ font: 400 15.5px Plex, sans-serif; fill: #3b4150; }}
.mt {{ font: 600 22px Plex, sans-serif; fill: {INK}; }}
.ml {{ font: 500 16px Plex, sans-serif; fill: {INK}; }}
.ll {{ font: 400 13px Plex, sans-serif; fill: {MUTED}; }}
.plus {{ font: 400 28px Plex, sans-serif; fill: {MUTED}; }}
.strip {{ font: 400 15px Plex, sans-serif; fill: {MUTED}; }}
.ot {{ font: 500 16px Plex, sans-serif; fill: {INK}; }}
.feed {{ fill: none; stroke: #a3a7ae; stroke-width: 2.2; }}
.ln {{ fill: none; stroke: {INK}; stroke-width: 1.8; }}
.cap {{ font: 400 12.5px Plex, sans-serif; fill: #5b616b; }}
.pluss {{ font: 400 22px Plex, sans-serif; fill: {MUTED}; }}
.mm2 {{ font: 400 15px Plex, sans-serif; fill: #3b4150; }}
.cap2 {{ font: 400 11.5px Plex, sans-serif; fill: #6b7078; }}
.cap3 {{ font: 400 10.5px Plex, sans-serif; fill: #6b7078; }}
.mm {{ font: 400 12px Plex, sans-serif; fill: #3b4150; }}
.pline {{ stroke: #8a8f98; stroke-width: 1.6; stroke-dasharray: 7 6; }}
.pt {{ font: 600 11.5px Plex, sans-serif; letter-spacing: 1.5px; fill: #8a8f98; }}
#private {{ opacity: .55; transition: opacity .2s; }}
svg:has(#goal0:hover) #private, svg[data-focus="0"] #private {{ opacity: 0; }}
svg:has(#goal1:hover) #private, svg[data-focus="1"] #private {{ opacity: 1; }}
svg:has(#goal1:hover) .pline, svg[data-focus="1"] .pline {{ stroke: #0b7a3e; }}
svg:has(#goal1:hover) .pt, svg[data-focus="1"] .pt {{ fill: #0b7a3e; }}
.tb {{ font: 600 12px Plex, sans-serif; letter-spacing: 1.5px; fill: {MUTED}; }}
.tl {{ font: 400 13px Plex, sans-serif; fill: #3b4150; }}
.dim, .goal {{ transition: opacity .2s; }}
.goal {{ cursor: pointer; }}
svg:has(#goal0:hover) .dim:not(.rel0), svg:has(#goal1:hover) .dim:not(.rel1), svg:has(#goal2:hover) .dim:not(.rel2),
svg[data-focus="0"] .dim:not(.rel0), svg[data-focus="1"] .dim:not(.rel1), svg[data-focus="2"] .dim:not(.rel2) {{ opacity: .15; }}
.otl {{ font: 400 12.5px Plex, sans-serif; fill: #6b7078; }}
{DARK_CSS_RAW}
</style>
<marker id="mg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#a3a7ae"/></marker>
<marker id="mk" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
{markers}
</defs>
<rect class="bg" width="{W}" height="{H}" fill="#ffffff"/>
{chr(10).join(out)}
</svg>'''
# The selected-tab highlight steps aside while the figure is hovered
svg = re.sub(r'(\[data-focus="\d"\])', r'\1:not(:hover)', svg)
open(OUT_SVG, "w").write(svg)
