"""Homepage figure: add your method or your data, on three example benchmarks."""
import json
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
V = os.environ.get("V") == "1"  # vertical layout for phones
src = open("overview.py").read()
head = src[:src.index("import os\nV = os.environ")]
tail = src[src.index("DARK = {"):]
house = json.load(open("data/house_mae2.json"))
ts = json.load(open("data/tsfm_wql_median.json"))
llm = json.load(open("data/nanogpt_curves.json"))
EMG = {k: v for k, v in json.load(open("data/emg_codabench_scores.json")).items()
       if isinstance(v, dict)}
BCI = {"MeanLogReg": 0.395672, "EEGNet": 0.362283, "REVE": 0.375498}  # PROTEUS warm-up, seed 42
EXAMPLES = {
    "house": dict(
        methods=["Linear regression", "Random forest"], yours="TabICL", role="your method", yours_note="e.g. TabICL, a foundation model",
        task=["Every method predicts prices", "for the same held-out homes."],
        run="https://github.com/benchopt/benchmark_house_prices",
        data_note="e.g. California homes",
        title="Average price error ($)", sub="on held-out homes · lower is better",
        sets=["Ames", "California"], base=0,
        values={m: [house["Ames"][m], house["California"][m]] for m in ["Linear regression", "Random forest", "TabICL"]},
        fmt=lambda v: f"${v / 1000:.1f}k"),
    "llm": dict(
        methods=["Adam", "Muon"], yours="Scion", role="your optimizer", yours_note="e.g. Scion, a new optimizer",
        task=["Each optimizer trains the same", "model on the same text."],
        run="https://benchopt.github.io/results/benchmark_nanogpt_benchmark_nanogpt_benchopt_run_2026-02-20_22h18m17.html",
        data_note="e.g. another text corpus",
        title="Validation loss", sub="during training · lower is better", curves=llm,
        sets=["FineWeb"], base=3.0,
        values={m: [llm[m][1][-1]] for m in ["Adam", "Muon", "Scion"]},
        fmt=lambda v: f"{v:.2f}"),
    "ts": dict(
        methods=["Chronos-2", "Toto-2.0"], yours="TabICL", role="your model", yours_note="e.g. TabICL, a foundation model",
        task=["Every model forecasts the same", "held-out stretches of each series."],
        run="https://github.com/benchopt/benchmark_tsfm",
        data_note="e.g. fev-bench series",
        title="Foundation model forecast error", sub="WQL, median over series · lower is better",
        sets=["GiftEval", "fev-bench"], base=0,
        values={"Chronos-2": [ts["GiftEval"]["Chronos2"], ts["FEV"]["Chronos2"]],
                "Toto-2.0": [ts["GiftEval"]["Toto-2.0"], ts["FEV"]["Toto-2.0"]],
                "TabICL": [ts["GiftEval"]["TabICL-v2"], ts["FEV"]["TabICL-v2"]]},
        fmt=lambda v: f"{v:.3f}"),
    "bci": dict(
        methods=["MeanPose", "EEGNet"], yours="ConvPose", role="your submission", yours_note="e.g. ConvPose, a temporal CNN",
        task=["Every submission predicts hand pose", "for the same held-out users."],
        run="https://www.codabench.org/competitions/18482/",
        data_title="+ Private data", data_note="e.g. sealed test users",
        title="Hand pose from wrist EMG", sub="EEG/EMG Foundation Challenge 2026",
        logo=open("data/ni_logo_b64.txt").read(),
        sets=["Public test", "Sealed test"], set2_tag="private", base=17, axis_note=True,
        # Codabench 18482 submissions 1073100/1073106/1073107, 8 training users (bci_results/emg_codabench_scores.json)
        values={k: [v["public"], v["private"]] for k, v in EMG.items()},
        fmt=lambda v: f"{v:.1f}°"),
}
OUT = "example_v.svg" if V else "example.svg"
ns = {"EXAMPLES": EXAMPLES, "V": V, "OUT_SVG": f"standalone/{OUT}"}
exec(head, ns)
exec(r'''
import base64
import textwrap
HL, HL_FILL, GREY = "#0b7a3e", "#eaf5ee", "#9aa1ab"
DATA, DATA_FILL, DATA_SOFT = "#2a5caa", "#ecf1fa", "#a9c0e8"
# the vertical layout moves the results frame below the benchmark
# results frame geometry: square on the right, or wide and short below the benchmark
if V:
    FRAME, TX, TY, LEGY = (20, 606, 520, 250), 280, 634, 668
    LOGO, LOGOT = (38, 618), 86
    LABX, LABDY, BARX, BARDY, ROW0, ROWH, BARW, AXY = 38, 14, 190, 0, 696, 46, 290, 848
    CURVE, CLAB = (86, 380, 664, 812), (398, 422, [686, 706, 726])
else:
    FRAME, TX, TY, LEGY = (860, 110, 320, 320), 1020, 140, 176
    LOGO, LOGOT = (878, 124), 926
    LABX, LABDY, BARX, BARDY, ROW0, ROWH, BARW, AXY = 880, 4, 880, 12, 208, 66, 232, 405
    CURVE, CLAB = (925, 1155, 185, 362), (1030, 1054, [205, 225, 245])
VX = [100, 280, 460]  # method columns of the vertical layout
STEPS = [(280, 86), None, None] if V else [(175, 86), (600, 86), (1020, 86)]
for xy, s in zip(STEPS, ["Start with an existing benchmark", "Benchopt runs each method", "Compare the results"]):
    if xy:
        text(*xy, s, "step", "middle")
add('<g transform="translate(0,0)">')

if V:
    # methods in one row, each with its lane into the benchmark; the long green lane
    # arrives from the right, so its head sits slightly right of the line to look centered
    add('<defs><marker id="mhs" viewBox="0 0 10 10" refX="3.6" refY="6.5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#0b7a3e"/></marker></defs>')
    for k, x in enumerate(VX):
        c, fill = (HL, HL_FILL) if k == 2 else (GREY, "#ffffff")
        box(x - 80, 110, 160, 106, c, fill, sw=3 if k == 2 else 2, r=14, dash="7 5" if k == 2 else None)
        gear(x, 134, 14, c, fill)
        lx = 170 + 40 * k
        # the green line stops inside its shifted head, which reaches down to 276
        end = 267 if k == 2 else 276
        add(f'<path d="M{x},218 C{x},248 {lx},238 {lx},{min(end, 266)} L{lx},{end}" fill="none" stroke="{c}" '
            f'stroke-width="{3.4 if k == 2 else 2.6}" marker-end="url(#{"mhs" if k == 2 else "mgr"})"/>')
    text(VX[2], 172, "+ Your method", "card hl", "middle")

    # the benchmark: a large logo over small data and metric icons
    box(20, 280, 380, 262, INK, "#fafaf8", sw=3, r=22)
    for cls, f in [("logo", "black"), ("logo-dark", "white")]:
        b64 = base64.b64encode(open(f"../sharedimages/svg/benchopt_logo_{f}_path.svg", "rb").read()).decode()
        add(f'<image class="{cls}" x="125" y="290" width="170" height="104" href="data:image/svg+xml;base64,{b64}"/>')
    box(90, 410, 110, 72, INK, "#ffffff", sw=2, r=12)
    for k, c in enumerate([GREY, GREY, DATA]):
        cylinder(122 + 23 * k, 436, 17, 24, c)
    text(145, 472, "same data", "inbox", "middle")
    box(220, 410, 110, 72, INK, "#ffffff", sw=2, r=12)
    for k, (h, c) in enumerate(zip([14, 23, 31, 19], ["#e3c4ef", "#c48ddd", "#9b4fc0", "#6e2a8f"])):
        add(f'<rect x="{245 + 15 * k}" y="{452 - h}" width="11" height="{h}" rx="2" fill="{c}"/>')
    add('<line x1="240" y1="453" x2="310" y2="453" stroke="#1f2328" stroke-width="1.4"/>')
    text(275, 472, "same metric", "inbox", "middle")
    add('<path d="M280,546 L280,600" fill="none" stroke="#9aa1ab" stroke-width="2.6" marker-end="url(#mgr)"/>')
    text(294, 578, "Compare the results", "step")

    # your data: a thin dashed card beside the benchmark
    box(430, 300, 112, 242, DATA, DATA_FILL, sw=3, r=14, dash="7 5")
    cylinder(486, 345, 24, 30, DATA)
    add(f'<path d="M428,420 L404,420" fill="none" stroke="{DATA}" stroke-width="3.4" marker-end="url(#md)"/>')

else:
    # left: card frames and lanes, shared by every example
    lanes = [235, 265, 295]
    for k, y in enumerate([140, 240, 340]):
        c, fill = (HL, HL_FILL) if k == 2 else (GREY, "#ffffff")
        box(40, y, 270, 70, c, fill, sw=3 if k == 2 else 2, r=14, dash="7 5" if k == 2 else None)
        gear(82, y + 35, 15, c, fill)
        add(f'<path d="M310,{y + 35} C350,{y + 35} 350,{lanes[k]} 386,{lanes[k]} L404,{lanes[k]}" fill="none" stroke="{c}" '
            f'stroke-width="{3.4 if k == 2 else 2.6}" marker-end="url(#{"mh" if k == 2 else "mgr"})"/>')
    text(112, 372, "+ Your method", "card hl")

    # center: the benchmark, generic data and metric
    box(410, 110, 380, 320, INK, "#fafaf8", sw=3, r=22)
    for cls, f in [("logo", "black"), ("logo-dark", "white")]:
        b64 = base64.b64encode(open(f"../sharedimages/svg/benchopt_logo_{f}_path.svg", "rb").read()).decode()
        add(f'<image class="{cls}" x="555" y="124" width="90" height="55" href="data:image/svg+xml;base64,{b64}"/>')
    box(450, 205, 140, 120, INK, "#ffffff", sw=2.2, r=14)
    for k, c in enumerate([GREY, GREY, DATA]):
        cylinder(490 + 30 * k, 255, 24, 34, c)
    text(520, 305, "same data", "inbox", "middle")
    box(610, 205, 140, 120, INK, "#ffffff", sw=2.2, r=14)
    for k, (h, c) in enumerate(zip([22, 36, 48, 30], ["#e3c4ef", "#c48ddd", "#9b4fc0", "#6e2a8f"])):
        add(f'<rect x="{640 + 20 * k}" y="{280 - h}" width="14" height="{h}" rx="2" fill="{c}"/>')
    add('<line x1="632" y1="281" x2="728" y2="281" stroke="#1f2328" stroke-width="1.6"/>')
    text(680, 305, "same metric", "inbox", "middle")
    for k, c in enumerate([GREY, GREY, HL]):
        add(f'<path d="M790,{lanes[k]} L846,{lanes[k]}" fill="none" stroke="{c}" stroke-width="{3.4 if k == 2 else 2.6}" '
            f'marker-end="url(#{"mh" if k == 2 else "mgr"})"/>')

    # your data: a dashed blue card feeding the benchmark
    box(450, 470, 300, 64, DATA, DATA_FILL, sw=3, r=14, dash="7 5")
    for k in range(3):
        cylinder(482 + 20 * k, 502, 15, 22, DATA)
    add(f'<path d="M600,468 L600,437" fill="none" stroke="{DATA}" stroke-width="3.4" marker-end="url(#md)"/>')

# right: results frame
box(*FRAME, INK, "#ffffff", sw=2.2, r=14)

# one layer of content per example
for key, ex in EXAMPLES.items():
    add(f'<g class="ex ex-{key}">')
    names = ex["methods"] + [ex["yours"]]
    if V:
        for k, name in enumerate(ex["methods"]):
            text(VX[k], 186, name, "card", "middle")
        for j, line in enumerate(ex["yours_note"].split(", ")):
            text(VX[2], 190 + 14 * j, line, "cardsub", "middle")
        text(210, 508, ex["task"][0], "fixed", "middle")
        text(210, 530, ex["task"][1], "fixed", "middle")
        for j, word in enumerate(ex.get("data_title", "+ Your data").rsplit(" ", 1)):
            text(486, 398 + 20 * j, word, "card dt", "middle")
        for j, line in enumerate(textwrap.wrap(ex["data_note"], 14)):
            text(486, 450 + 16 * j, line, "cardsub", "middle")
        if ex.get("set2_tag") == "private":
            lock(486, 512, DATA, 1.0)
    else:
        for k, name in enumerate(ex["methods"]):
            text(112, 140 + 100 * k + 42, name, "card")
        text(112, 394, ex["yours_note"], "cardsub")
        text(600, 370, ex["task"][0], "fixed", "middle")
        text(600, 394, ex["task"][1], "fixed", "middle")
        text(548, 497, ex.get("data_title", "+ Your data"), "card dt")
        text(548, 518, ex["data_note"], "cardsub")
        if ex.get("set2_tag") == "private":
            lock(722, 497, DATA, 1.0)
    if "logo" in ex:
        add(f'<image x="{LOGO[0]}" y="{LOGO[1]}" width="38" height="38" href="data:image/png;base64,{ex["logo"]}"/>')
        text(LOGOT, TY, ex["title"], "pill")
        text(LOGOT, TY + 20, ex["sub"], "cardsub")
    else:
        text(TX, TY, ex["title"], "pill", "middle")
        text(TX, TY + 21, ex["sub"], "cardsub", "middle")
    if "curves" in ex:
        # training curves: loss against time
        X0, X1, Y0, Y1 = CURVE
        T1, L0, L1 = 24, 3.25, 4.6
        px = lambda t: X0 + (X1 - X0) * min(t / 60, T1) / T1
        py = lambda v: Y1 - (Y1 - Y0) * (min(max(v, L0), L1) - L0) / (L1 - L0)
        for v in [3.5, 4.0, 4.5]:
            add(f'<line x1="{X0}" y1="{py(v):.1f}" x2="{X1}" y2="{py(v):.1f}" stroke="#dcdcd6" stroke-width="1"/>')
            text(X0 - 8, py(v) + 4, f"{v:.1f}", "tick", "end")
        for t in [0, 10, 20]:
            text(px(60 * t), Y1 + 17, str(t), "tick", "middle")
        add(f'<line x1="{X0}" y1="{Y1}" x2="{X1}" y2="{Y1}" stroke="#1f2328" stroke-width="1.4"/>')
        add(f'<line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y1}" stroke="#1f2328" stroke-width="1.4"/>')
        text((X0 + X1) / 2, Y1 + 34, "training time (min)", "tick", "middle")
        for k, name in enumerate(names):
            hl = k == 2
            c = HL if hl else GREY
            ts_, vs = ex["curves"][name]
            keep = [(t, v) for t, v in zip(ts_, vs) if t / 60 <= T1 and v <= L1]
            pts = " ".join(f"{px(t):.1f},{py(v):.1f}" for t, v in keep)
            add(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{3.6 if hl else 2.6}" stroke-linejoin="round" stroke-linecap="round"/>')
        # direct labels, stacked to the right of the curves' ends
        for k, (name, y) in enumerate(zip(names, CLAB[2])):
            hl = k == 2
            add(f'<line x1="{CLAB[0]}" y1="{y - 4}" x2="{CLAB[0] + 18}" y2="{y - 4}" stroke="{HL if hl else GREY}" stroke-width="{3.6 if hl else 2.6}" stroke-linecap="round"/>')
            text(CLAB[1], y, name, "barlab" + (" hl" if hl else ""))
            if hl:
                text(CLAB[1], y + 17, f"({ex['role']})", "barlab hl")
        add("</g>")
        continue
    two = len(ex["sets"]) == 2
    # legend: which bar is which dataset
    lx = TX - (112 if two else 40)
    add(f'<rect x="{lx}" y="{LEGY}" width="12" height="12" rx="2" fill="{GREY}"/>')
    text(lx + 18, LEGY + 10.5, ex["sets"][0], "legend")
    if two:
        dx = max(105, 8 * len(ex["sets"][0]) + 40)
        add(f'<rect x="{lx + dx}" y="{LEGY}" width="12" height="12" rx="2" fill="{DATA_SOFT}"/>')
        text(lx + dx + 18, LEGY + 10.5, ex["sets"][1] + " · " + ex.get("set2_tag", "your data"), "legend dt")
    vmax = max(v for vals in ex["values"].values() for v in vals if v is not None) * 1.04
    span = 280 - 0
    x0 = BARX
    width = lambda v: BARW * (v - ex["base"]) / (vmax - ex["base"])
    for k, name in enumerate(names):
        hl = k == 2
        y = ROW0 + ROWH * k
        if V:
            # names in a column left of the bars, the role on a second line
            text(LABX, y + LABDY, name, "barlab" + (" hl" if hl else ""))
            if hl:
                text(LABX, y + LABDY + 16, f"({ex['role']})", "barlab hl")
        else:
            text(LABX, y + LABDY, f"{name} ({ex['role']})" if hl else name, "barlab" + (" hl" if hl else ""))
        vals = ex["values"][name]
        hs = [17, 17] if two else [26]
        for j, v in enumerate(vals):
            yy = y + BARDY + 20 * j
            if v is None:
                # sealed score, not revealed yet
                add(f'<rect x="{x0}" y="{yy}" width="150" height="{hs[j]}" rx="3" fill="none" stroke="{HL if hl else DATA}" stroke-width="1.5" stroke-dasharray="4 3"/>')
                lock(x0 + 14, yy + hs[j] / 2 - 1, HL if hl else DATA, .7)
                text(x0 + 26, yy + hs[j] / 2 + 4.5, "sealed", "sealed")
                continue
            if j == 0:
                fill, stroke, cls = (HL if hl else GREY), "none", "barval"
            else:
                fill, stroke, cls = ("url(#mixed)" if hl else DATA_SOFT), "none", ("barval" if hl else "barval2")
            w = width(v)
            add(f'<rect x="{x0}" y="{yy}" width="{w:.1f}" height="{hs[j]}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
            if fill.startswith("url"):
                # values of striped bars sit just outside, for readability
                text(x0 + w + 6, yy + hs[j] / 2 + 5, ex["fmt"](v), "barout")
            else:
                text(x0 + w - 6, yy + hs[j] / 2 + 5, ex["fmt"](v), cls, "end")
    if ex.get("axis_note"):
        text(x0, AXY, f"axis from {ex['base']}°", "tick")
        text(x0 + BARW + 38, AXY, "lower is better", "tick", "end")
    if "chance" in ex:
        xc = x0 + width(ex["chance"])
        # chance level, marked across each bar only so it never crosses a label
        for k in range(len(names)):
            yb = 208 + 66 * k + 12
            add(f'<line x1="{xc:.1f}" y1="{yb - 4}" x2="{xc:.1f}" y2="{yb + 21}" stroke="#1f2328" stroke-width="1.6" stroke-dasharray="3 3"/>')
        text(xc, 405, "chance", "tick", "middle")
        text(x0 + 270, 405, f"higher is better · axis from {100 * ex['base']:.0f}%", "tick", "end")
    add("</g>")
add("</g>")
''', ns)
VB = "0 62 560 808" if V else "0 62 1200 488"
_, _, VW, VH = VB.split()
tail = tail.replace('viewBox="0 0 {W} {H}" width="{W}" height="{H}"', f'viewBox="{VB}" width="{VW}" height="{VH}"')
tail = tail.replace('<rect class="bg" width="{W}" height="{H}"', '<rect class="bg" width="1200" height="1400"' if V else '<rect class="bg" width="1200" height="550"')
extra = r"""
.ex {{ display: none; }}
.pill-btn {{ cursor: pointer; }}
.sealed {{ font: italic 500 12px Plex, sans-serif; fill: #2a5caa; }}
.mock {{ font: italic 600 11.5px Plex, sans-serif; fill: #c2410c; }}
.barout {{ font: 600 12.5px Plex, sans-serif; fill: #1f2328; }}
.fixed {{ font: 600 16px Plex, sans-serif; fill: #1f2328; }}
.exlab {{ font: 500 14px Plex, sans-serif; fill: #6b7078; }}
.pill-bg {{ fill: #ffffff; stroke: #c9ccd2; stroke-width: 1.5; transition: fill .15s; }}
.pill-lab {{ font: 500 13.5px Plex, sans-serif; fill: #3b4150; pointer-events: none; }}
.pill-btn:hover .pill-bg {{ fill: #f1f2f4; }}
svg:not([data-example]) .pill-house .pill-bg, svg[data-example="house"] .pill-house .pill-bg,
svg[data-example="llm"] .pill-llm .pill-bg, svg[data-example="ts"] .pill-ts .pill-bg, svg[data-example="bci"] .pill-bci .pill-bg {{ fill: #1f2328; stroke: #1f2328; }}
svg:not([data-example]) .pill-house .pill-lab, svg[data-example="house"] .pill-house .pill-lab,
svg[data-example="llm"] .pill-llm .pill-lab, svg[data-example="ts"] .pill-ts .pill-lab, svg[data-example="bci"] .pill-bci .pill-lab {{ fill: #ffffff; }}
svg:not([data-example]) .ex-house, svg[data-example="house"] .ex-house, svg[data-example="llm"] .ex-llm, svg[data-example="ts"] .ex-ts, svg[data-example="bci"] .ex-bci {{ display: inline; }}
.ttl {{ font: 600 24px Plex, sans-serif; fill: #1f2328; }}
.step {{ font: 500 15px Plex, sans-serif; fill: #6b7078; letter-spacing: .3px; }}
.card {{ font: 600 17px Plex, sans-serif; fill: #1f2328; }}
.card.hl, .barlab.hl {{ fill: #0b7a3e; }}
.card.dt, .legend.dt {{ fill: #2a5caa; }}
.cardsub {{ font: 400 13px Plex, sans-serif; fill: #6b7078; }}
.inbox {{ font: 500 14px Plex, sans-serif; fill: #3b4150; }}
.pill {{ font: 600 17px Plex, sans-serif; fill: #1f2328; }}
.legend {{ font: 500 13px Plex, sans-serif; fill: #3b4150; }}
.barlab {{ font: 600 14px Plex, sans-serif; fill: #3b4150; }}
.barval {{ font: 600 12.5px Plex, sans-serif; fill: #ffffff; }}
.barval2 {{ font: 600 12.5px Plex, sans-serif; fill: #1d3768; }}
.tick {{ font: 400 11.5px Plex, sans-serif; fill: #6b7078; }}
"""
dark = """
{p} .ttl, {p} .card, {p} .pill, {p} .fixed {{ fill: #e6e8ec; }}
{p} .barout {{ fill: #e6e8ec; }}
{p} .sealed {{ fill: #7fa8ee; }}

{p} .inbox, {p} .legend, {p} .barlab {{ fill: #c3c8d0; }}
{p} .card.hl, {p} .barlab.hl {{ fill: #3db36f; }}
{p} .card.dt, {p} .legend.dt {{ fill: #5b8fe6; }}
{p} .pill-bg {{ fill: #20242c; stroke: #4a505c; }}
{p} .pill-lab {{ fill: #c3c8d0; }}
{p} .pill-btn:hover .pill-bg {{ fill: #2a2f3a; }}
{p}:not([data-example]) .pill-house .pill-bg, {p}[data-example="house"] .pill-house .pill-bg,
{p}[data-example="llm"] .pill-llm .pill-bg, {p}[data-example="ts"] .pill-ts .pill-bg, {p}[data-example="bci"] .pill-bci .pill-bg {{ fill: #e6e8ec; stroke: #e6e8ec; }}
{p}:not([data-example]) .pill-house .pill-lab, {p}[data-example="house"] .pill-house .pill-lab,
{p}[data-example="llm"] .pill-llm .pill-lab, {p}[data-example="ts"] .pill-ts .pill-lab, {p}[data-example="bci"] .pill-bci .pill-lab {{ fill: #14181e; }}
"""
dbl = lambda t: t.replace("{", "{{").replace("}", "}}")
extra += dbl(dark.format(p='svg[data-theme="dark"]')) + "@media (prefers-color-scheme: dark) {{" + dbl(dark.format(p='svg:not([data-theme="light"])')) + "}}\n"
markers = r"""<marker id="mgr" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#9aa1ab"/></marker>
<marker id="mh" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#0b7a3e"/></marker>
<pattern id="mixed" patternUnits="userSpaceOnUse" width="9" height="9" patternTransform="rotate(45)"><rect width="9" height="9" fill="#0b7a3e"/><rect width="4" height="9" fill="#a9c0e8"/></pattern>
<marker id="md" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#2a5caa"/></marker>
"""
tail = tail.replace("</style>\n", extra + "</style>\n" + markers, 1)
exec(tail, ns)
