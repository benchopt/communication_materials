"""Benchopt 1.10 & 1.11 release video (about 27 s, captions only, light theme).

Render from this folder:
    manim -ql release_video.py BenchoptRelease   # preview
    manim -qh release_video.py BenchoptRelease   # 1080p
The video builds the landing page figure "add your method or your data"
(landing_figures/example.py at the root of this repository), switches it to the
other example benchmarks, then lists the new features of 1.10 and 1.11 next
to the vertical version of the figure. Both versions are given in the pixel
coordinates of their SVG and mapped to the screen by Fig.
"""
import json
import textwrap
from pathlib import Path

import manimpango
import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedVMobject, Dot, Ellipse, FadeIn, FadeOut,
    RESAMPLING_ALGORITHMS, GrowFromEdge, Group, ImageMobject, LaggedStart, Line, MoveAlongPath, Polygon,
    Rectangle, RoundedRectangle, Scene, Text, VGroup, VMobject, config, smooth,
)

HERE = Path(__file__).parent
COMM = HERE.parents[1]
FIGS = COMM / "landing_figures"
for f in [*(FIGS / "fonts").glob("*.ttf"), *(HERE / "fonts").glob("*.ttf")]:
    manimpango.register_font(str(f))
config.background_color = "#ffffff"

INK, MUTED, WHITE, PANEL = "#1f2328", "#6b7078", "#ffffff", "#fafaf8"
GREY, HL, HL_FILL, HL_SOFT = "#9aa1ab", "#0b7a3e", "#eaf5ee", "#7fb89a"
DATA, DATA_FILL, DATA_SOFT = "#2a5caa", "#ecf1fa", "#a9c0e8"
METRIC = ["#e3c4ef", "#c48ddd", "#9b4fc0", "#6e2a8f"]
ACC, ORANGE = "#7a68c8", "#e8601a"
FONTS = {400: "IBM Plex Sans", 500: "IBM Plex Sans Medium", 600: "IBM Plex Sans SemiBold"}
# The logo rendered by a browser from sharedimages/svg/benchopt_logo_black_path.svg,
# as manim's SVG import flattens its layered target. It is rendered at the widths
# shown at 1080p, in pixels, as manim scales images down without antialiasing.
LOGO_WIDTHS = [128, 260, 432, 1600]


def logo_image(width):
    """The logo, `width` units wide, from the rendering closest to its size."""
    px = width * 1920 / config.frame_width
    best = min((w for w in LOGO_WIDTHS if w >= .95 * px), default=LOGO_WIDTHS[-1])
    image = ImageMobject(str(HERE / "logo" / f"benchopt_logo_{best}.png"))
    image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
    return image.set(width=width)


def load(name):
    return json.loads((FIGS / "data" / name).read_text())


HOUSE, TS, LLM = load("house_mae2.json"), load("tsfm_wql_median.json"), load("nanogpt_curves.json")
EMG = {k: v for k, v in load("emg_codabench_scores.json").items() if isinstance(v, dict)}
# The examples of the landing page figure, as in example.py
EXAMPLES = {
    "house": dict(
        methods=["Linear regression", "Random forest"], yours="TabICL", role="your method",
        yours_note="e.g. TabICL, a foundation model",
        task=["Every method predicts prices", "for the same held-out homes."],
        data_note="e.g. California homes", title="Average price error ($)",
        sub="on held-out homes · lower is better", sets=["Ames", "California"], base=0,
        values={m: [HOUSE["Ames"][m], HOUSE["California"][m]] for m in ["Linear regression", "Random forest", "TabICL"]},
        fmt=lambda v: f"${v / 1000:.1f}k"),
    "llm": dict(
        methods=["Adam", "Muon"], yours="Scion", role="your optimizer", yours_note="e.g. Scion, a new optimizer",
        task=["Each optimizer trains the same", "model on the same text."],
        data_note="e.g. another text corpus", title="Validation loss", sub="during training · lower is better",
        curves=LLM),
    "bci": dict(
        methods=["MeanPose", "EEGNet"], yours="ConvPose", role="your submission", yours_note="e.g. ConvPose, a temporal CNN",
        task=["Every submission predicts hand pose", "for the same held-out users."],
        data_title="+ Private data", data_note="e.g. sealed test users",
        title="Hand pose from wrist EMG", sub="EEG/EMG Foundation Challenge 2026",
        sets=["Public test", "Sealed test"], set2_tag="private", base=17,
        values={k: [EMG[k]["public"], EMG[k]["private"]] for k in ["MeanPose", "EEGNet", "ConvPose"]},
        fmt=lambda v: f"{v:.1f}°"),
    "ts": dict(
        methods=["Chronos-2", "Toto-2.0"], yours="TabICL", role="your model", yours_note="e.g. TabICL, a foundation model",
        task=["Every model forecasts the same", "held-out stretches of each series."],
        data_note="e.g. fev-bench series", title="Foundation model forecast error",
        sub="WQL, median over series · lower is better", sets=["GiftEval", "fev-bench"], base=0,
        values={m: [TS["GiftEval"][k], TS["FEV"][k]] for m, k in
                [("Chronos-2", "Chronos2"), ("Toto-2.0", "Toto-2.0"), ("TabICL", "TabICL-v2")]},
        fmt=lambda v: f"{v:.3f}"),
}


class Fig:
    """Draw in the pixel coordinates of a figure, placed on the screen."""

    def __init__(self, width_px, cx, cy, center, width):
        self.u = width / width_px
        self.cx, self.cy, self.center = cx, cy, np.array(center)

    def P(self, x, y):
        return np.array([(x - self.cx) * self.u, (self.cy - y) * self.u, 0.0]) + self.center

    def text(self, s, px, color=INK, weight=400, mono=False, t2c=None):
        font = "IBM Plex Mono" if mono else FONTS[weight]
        return Text(s, font=font, color=color, font_size=px * self.u * 85, t2c=t2c or {})

    def label(self, s, x, y, px, color=INK, weight=400, align=None):
        edge = {"start": LEFT, "end": RIGHT}.get(align, np.zeros(3))
        return self.text(s, px, color, weight).move_to(self.P(x, y), aligned_edge=edge)

    def rbox(self, x, y, w, h, stroke=INK, fill=WHITE, sw=3, r=18, dash=False):
        u = self.u
        box = RoundedRectangle(width=w * u, height=h * u, corner_radius=r * u, stroke_color=stroke,
                               stroke_width=sw * 1.6, fill_color=fill, fill_opacity=1).move_to(self.P(x + w / 2, y + h / 2))
        if dash:
            border = DashedVMobject(box.copy().set_fill(opacity=0), num_dashes=int((w + h) / 9), dashed_ratio=.55)
            box = VGroup(box.set_stroke(width=0), border)
        return box

    def rect(self, x, y, w, h, color, r=0):
        return RoundedRectangle(width=w * self.u, height=h * self.u, corner_radius=r * self.u, stroke_width=0,
                                fill_color=color, fill_opacity=1).move_to(self.P(x + w / 2, y + h / 2))

    def cylinder(self, x, y, w, h, color):
        u, e = self.u, w * .3
        body = Rectangle(width=w * u, height=h * u, stroke_width=0, fill_color=color, fill_opacity=1).move_to(self.P(x, y))
        bottom = Ellipse(width=w * u, height=e * u, stroke_width=0, fill_color=color, fill_opacity=1).move_to(self.P(x, y + h / 2))
        top = Ellipse(width=w * u, height=e * u, stroke_color=WHITE, stroke_width=2, fill_color=color,
                      fill_opacity=1).move_to(self.P(x, y - h / 2))
        bands = VGroup(*[Ellipse(width=w * u, height=e * u).move_to(self.P(x, y - h / 2 + k * h / 4)).get_subcurve(.5, 1)
                         .set_stroke(WHITE, 2).set_fill(opacity=0) for k in (1, 2, 3)])
        return VGroup(body, bottom, bands, top)

    def gear(self, x, y, r, color, hole=WHITE, n=8):
        t = np.linspace(0, 2 * np.pi, 160, endpoint=False)
        rr = r * (0.78 + 0.22 * (np.clip(np.sin(n * t) * 3, -1, 1) + 1) / 2)
        body = Polygon(*[self.P(x + a * np.cos(b), y + a * np.sin(b)) for a, b in zip(rr, t)],
                       stroke_width=0, fill_color=color, fill_opacity=1)
        ring = Polygon(*[self.P(x + .42 * r * np.cos(b), y + .42 * r * np.sin(b)) for b in t],
                       stroke_width=0, fill_color=hole, fill_opacity=1)
        return VGroup(body, ring)

    def arrow(self, points, color=INK, sw=2.6, head=11):
        """Polyline, or cubic curve then a straight run, with a tip."""
        d = np.array(points[-1], float) - np.array(points[-2], float)
        # The shaft stops at the base of the head, so its stroke does not show past it
        base = np.array(points[-1], float) - d / np.linalg.norm(d) * head * .8
        shaft = VMobject(stroke_color=color, stroke_width=sw * 1.6)
        if len(points) == 5:
            shaft.set_points([self.P(*p) for p in points[:4]])
            shaft.add_line_to(self.P(*base))
        else:
            shaft.set_points_as_corners([self.P(*p) for p in [*points[:-1], base]])
        tip = Polygon(self.P(0, 0), self.P(-head, -head / 2), self.P(-head, head / 2), stroke_width=0, fill_color=color,
                      fill_opacity=1)
        tip.shift(-self.P(0, 0)).rotate(np.arctan2(-d[1], d[0]), about_point=np.zeros(3)).shift(self.P(*points[-1]))
        return VGroup(shaft, tip)

    def lock(self, x, y, color, s=1.0):
        t = np.linspace(0, np.pi, 20)
        shackle = VMobject(stroke_color=color, stroke_width=3 * s).set_points_as_corners(
            [self.P(x + 4.5 * s * np.cos(a), y - 5 * s - 4.5 * s * np.sin(a)) for a in t])
        return VGroup(shackle, self.rect(x - 7 * s, y - 2 * s, 14 * s, 10 * s, color, r=2 * s))

    def logo(self, x, y, w):
        return logo_image(w * self.u).move_to(self.P(x, y))

    def bars(self, ex, row0, rowh, barx, barw, bardy, labx, labdy, stacked_role):
        """Rows of the results: a label and one bar per dataset, per method."""
        names = ex["methods"] + [ex["yours"]]
        two = len(ex["sets"]) == 2
        vmax = max(v for vals in ex["values"].values() for v in vals) * 1.04
        rows = []
        for k, name in enumerate(names):
            hl, y = k == 2, row0 + rowh * k
            if hl and stacked_role:
                lab = VGroup(self.label(name, labx, y + labdy, 14.5, HL, 600, "start"),
                             self.label(f"({ex['role']})", labx, y + labdy + 16, 14.5, HL, 600, "start"))
            else:
                lab = self.label(f"{name} ({ex['role']})" if hl else name, labx, y + labdy, 14.5,
                                 HL if hl else INK, 600 if hl else 500, "start")
            bars = VGroup()
            for j, v in enumerate(ex["values"][name]):
                h, yy = (17 if two else 26), y + bardy + 20 * j
                w = barw * (v - ex["base"]) / (vmax - ex["base"])
                color = (HL if hl else GREY) if j == 0 else (HL_SOFT if hl else DATA_SOFT)
                ink = WHITE if (j == 0 or hl) else "#173f7a"
                bars.add(VGroup(self.rect(barx, yy, w, h, color, r=3),
                                self.label(ex["fmt"](v), barx + w - 6, yy + h / 2, 12.5, ink, 600, "end")))
            rows.append((lab, bars))
        return rows

    def legend(self, ex, tx, legy):
        lx = tx - 120
        first = VGroup(self.rect(lx, legy, 12, 12, GREY, r=2), self.label(ex["sets"][0], lx + 18, legy + 6, 12, INK, 400, "start"))
        dx = max(105, 8 * len(ex["sets"][0]) + 40)
        second = VGroup(self.rect(lx + dx, legy, 12, 12, DATA_SOFT, r=2),
                        self.label(ex["sets"][1] + " · " + ex.get("set2_tag", "your data"), lx + dx + 18, legy + 6, 12,
                                   DATA, 400, "start"))
        return first, second


# The wide figure across the screen, above the captions; the vertical one on the left
WIDE = Fig(1200, 600, 306, [0, .45, 0], 12.6)
TALL = Fig(560, 280, 470, [-4.75, .1, 0], 4.3)


class BenchoptRelease(Scene):
    def caption(self, s, detail=None):
        new = VGroup(WIDE.text(s, 27, INK, 600))
        if detail:
            new.add(WIDE.text(detail, 20, MUTED))
        new.arrange(DOWN, buff=.12).move_to([0, -3.35, 0])
        anims = [FadeIn(new, shift=UP * .1)]
        if getattr(self, "_caption", None) is not None:
            anims.append(FadeOut(self._caption))
        self.play(*anims, run_time=.4)
        self._caption = new

    def pulse(self, path, color=ACC, run_time=.25):
        dot = Dot(radius=.06, color=color).move_to(path.get_start())
        self.add(dot)
        self.play(MoveAlongPath(dot, path), run_time=run_time, rate_func=smooth)
        self.remove(dot)

    def construct(self):
        self.hook()
        self.benchmark()
        self.solvers()
        self.dataset()
        self.other_tasks()
        self.features()
        self.close()

    # ---- the catch, also the thumbnail
    def hook(self):
        logo = logo_image(3.2).move_to([0, 1.5, 0])
        line = VGroup(WIDE.text("Better run a benchmark on your data", 40, INK, 600,
                                t2c={"run a benchmark on your data": ORANGE}),
                      WIDE.text("than stare at a leaderboard.", 40, INK, 600)).arrange(DOWN, buff=.2)
        line.move_to([0, -.6, 0])
        self.add(logo, line)
        self.wait(3.0)
        self.play(FadeOut(logo), FadeOut(line), run_time=.4)

    # ---- the benchmark, its data and its metric
    def benchmark(self):
        f = WIDE
        self.caption("1. Build the benchmark", "the data and the metrics, written once")
        frame = f.rbox(410, 110, 380, 320, INK, PANEL, sw=3, r=22)
        self.play(Create(frame), FadeIn(f.logo(600, 151.5, 90)), run_time=.7)
        data = VGroup(f.rbox(450, 205, 140, 120, INK, WHITE, sw=2.2, r=14),
                      *[f.cylinder(490 + 30 * k, 255, 24, 34, GREY) for k in range(3)],
                      f.label("same data", 520, 300, 15))
        metric = VGroup(f.rbox(610, 205, 140, 120, INK, WHITE, sw=2.2, r=14),
                        *[f.rect(640 + 20 * k, 280 - h, 14, h, c, r=2) for k, (h, c) in enumerate(zip([22, 36, 48, 30], METRIC))],
                        Line(f.P(632, 281), f.P(728, 281), stroke_color=INK, stroke_width=2.5),
                        f.label("same metric", 680, 300, 15))
        self.play(FadeIn(data, shift=DOWN * .15), run_time=.45)
        self.play(FadeIn(metric, shift=DOWN * .15), run_time=.45)
        self.layer = VGroup(self.task_text("house"))
        self.play(FadeIn(self.layer[0]), run_time=.35)

    def task_text(self, key):
        return VGroup(*[WIDE.label(s, 600, y, 16, INK, 500) for s, y in zip(EXAMPLES[key]["task"], [370, 394])])

    def method_texts(self, key):
        ex, f = EXAMPLES[key], WIDE
        return VGroup(*[f.label(n, 112, 175 + 100 * k, 17, INK, 500, "start") for k, n in enumerate(ex["methods"])],
                      f.label(ex["yours_note"], 112, 388, 11.5, MUTED, 400, "start"))

    def results_head(self, key):
        ex, f = EXAMPLES[key], WIDE
        return VGroup(f.label(ex["title"], 1020, 140, 16, INK, 600), f.label(ex["sub"], 1020, 161, 12, MUTED))

    # ---- solvers plug in and give the first results
    def solvers(self):
        f, ex = WIDE, EXAMPLES["house"]
        self.caption("2. Add solvers", "each one runs on the same data, the results come out")
        lanes = [235, 265, 295]
        frame = f.rbox(860, 110, 320, 320, INK, WHITE, sw=2.2, r=14)
        names, head = self.method_texts("house"), self.results_head("house")
        legend1, self.legend2 = f.legend(ex, 1020, 176)
        rows = f.bars(ex, 208, 66, 880, 232, 12, 880, 4, False)
        for k, y in enumerate([140, 240, 340]):
            hl = k == 2
            c, fill = (HL, HL_FILL) if hl else (GREY, WHITE)
            card = VGroup(f.rbox(40, y, 270, 70, c, fill, sw=3 if hl else 2, r=14, dash=hl), f.gear(82, y + 35, 15, c, fill))
            if hl:
                card.add(f.label("+ Your method", 112, y + 25, 17, HL, 600, "start"))
            lane_in = f.arrow([(310, y + 35), (350, y + 35), (350, lanes[k]), (386, lanes[k]), (404, lanes[k])], c, 3.4 if hl else 2.6)
            lane_out = f.arrow([(790, lanes[k]), (846, lanes[k])], c, 3.4 if hl else 2.6)
            name = names[2] if hl else names[k]
            anims = [FadeIn(card, shift=RIGHT * .4), FadeIn(name, shift=RIGHT * .4), Create(lane_in)]
            if k == 0:
                anims += [FadeIn(frame), FadeIn(head), FadeIn(legend1)]
            self.play(*anims, run_time=.4)
            self.pulse(lane_in[0])
            lab, bars = rows[k]
            self.play(Create(lane_out), FadeIn(lab), GrowFromEdge(bars[0], LEFT), run_time=.4)
        self.layer.add(names, head, legend1, *[r[0] for r in rows], *[r[1][0] for r in rows])
        self.second_bars = [r[1][1] for r in rows]

    # ---- a new dataset gives extra results for every solver
    def dataset(self):
        f = WIDE
        self.caption("3. Add a dataset", "every solver runs on it, the results extend")
        card = VGroup(f.rbox(450, 470, 300, 64, DATA, DATA_FILL, sw=3, r=14, dash=True),
                      *[f.cylinder(482 + 20 * k, 502, 15, 22, DATA) for k in range(3)])
        texts = self.data_texts("house")
        up = f.arrow([(600, 468), (600, 437)], DATA, 3.4)
        self.play(FadeIn(card, shift=UP * .4), FadeIn(texts, shift=UP * .4), run_time=.45)
        self.play(Create(up), FadeIn(f.cylinder(550, 255, 24, 34, DATA)), run_time=.35)
        self.play(FadeIn(self.legend2), LaggedStart(*[GrowFromEdge(b, LEFT) for b in self.second_bars], lag_ratio=.25),
                  run_time=.9)
        self.layer.add(texts, self.legend2, *self.second_bars)
        self.wait(.4)

    def data_texts(self, key):
        ex, f = EXAMPLES[key], WIDE
        texts = VGroup(f.label(ex.get("data_title", "+ Your data"), 548, 492, 17, DATA, 600, "start"),
                       f.label(ex["data_note"], 548, 515, 12.5, MUTED, 400, "start"))
        if ex.get("set2_tag") == "private":
            texts.add(f.lock(722, 497, DATA))
        return texts

    # ---- the same recipe on the other benchmarks of the figure
    def results(self, key):
        ex, f = EXAMPLES[key], WIDE
        if "curves" not in ex:
            first, second = f.legend(ex, 1020, 176)
            rows = f.bars(ex, 208, 66, 880, 232, 12, 880, 4, False)
            return VGroup(first, second, *[VGroup(lab, bars) for lab, bars in rows])
        X0, X1, Y0, Y1 = 925, 1155, 185, 362
        T1, L0, L1 = 24, 3.25, 4.6

        def pt(t, v):
            return f.P(X0 + (X1 - X0) * min(t / 60, T1) / T1, Y1 - (Y1 - Y0) * (min(max(v, L0), L1) - L0) / (L1 - L0))

        g = VGroup(Line(f.P(X0, Y1), f.P(X1, Y1), stroke_color=INK, stroke_width=2.2),
                   Line(f.P(X0, Y0), f.P(X0, Y1), stroke_color=INK, stroke_width=2.2),
                   f.label("training time (min)", (X0 + X1) / 2, Y1 + 30, 12, MUTED))
        for v in [3.5, 4.0, 4.5]:
            g.add(Line(pt(0, v), pt(60 * T1, v), stroke_color="#dcdcd6", stroke_width=1.5),
                  f.label(f"{v:.1f}", X0 - 14, Y1 - (Y1 - Y0) * (v - L0) / (L1 - L0), 12, MUTED))
        for k, name in enumerate(ex["methods"] + [ex["yours"]]):
            hl = k == 2
            ts_, vs = ex["curves"][name]
            pts = [pt(t, v) for t, v in zip(ts_, vs) if t / 60 <= T1 and v <= L1]
            c, sw, y = (HL, 5) if hl else (GREY, 3.5), None, [205, 225, 245][k]
            g.add(VMobject(stroke_color=c[0], stroke_width=c[1]).set_points_as_corners(pts),
                  Line(f.P(1030, y - 4), f.P(1048, y - 4), stroke_color=c[0], stroke_width=c[1]),
                  f.label(f"{name} ({ex['role']})" if hl else name, 1054, y - 4, 13, HL if hl else INK,
                          600 if hl else 500, "start"))
        return g

    def other_tasks(self):
        self.caption("Same recipe, any task", "optimizers, EEG/EMG challenge, time series foundation models")
        for key in ["llm", "bci", "ts"]:
            new = VGroup(self.task_text(key), self.method_texts(key), self.results_head(key), self.data_texts(key),
                         self.results(key))
            self.play(FadeOut(self.layer), FadeIn(new), run_time=.45)
            self.layer = new
            self.wait(1.6)

    # ---- what is new in 1.10 and 1.11, next to the vertical figure
    def tall_figure(self):
        f = TALL
        g = Group()
        for k, (x, c, fill) in enumerate([(160, GREY, WHITE), (400, HL, HL_FILL)]):
            g.add(f.rbox(x - 95, 110, 190, 74, c, fill, sw=2.5, r=14), f.gear(x - 62, 147, 15, c, fill),
                  f.label(f"Method {k + 1}", x - 38, 147, 19, HL if k else INK, 600 if k else 500, "start"),
                  f.arrow([(x, 186), (x, 232)], c, 3.6, head=20))
        g.add(f.rbox(40, 236, 480, 250, INK, PANEL, sw=3, r=22), f.logo(280, 302, 200),
              f.rbox(95, 368, 160, 100, INK, WHITE, sw=2.2, r=14),
              *[f.cylinder(135 + 40 * k, 405, 30, 40, c) for k, c in enumerate([GREY, GREY, DATA])],
              f.label("same data", 175, 451, 17), f.rbox(305, 368, 160, 100, INK, WHITE, sw=2.2, r=14),
              *[f.rect(338 + 24 * k, 428 - h, 17, h, c, r=2) for k, (h, c) in enumerate(zip([20, 34, 46, 28], METRIC))],
              Line(f.P(330, 429), f.P(440, 429), stroke_color=INK, stroke_width=2.2),
              f.label("same metric", 385, 451, 17),
              f.arrow([(280, 488), (280, 552)], GREY, 3.6, head=20), f.rbox(40, 556, 480, 250, INK, WHITE, sw=2.2, r=14),
              f.label("Compare the results", 280, 588, 19, INK, 600))
        # left: bars per method and dataset, on their axis; right: the curves of the runs
        g.add(Line(f.P(70, 616), f.P(70, 758), stroke_color=INK, stroke_width=2.2))
        for k, (c, soft) in enumerate([(GREY, DATA_SOFT), (HL, HL_SOFT)]):
            y = 626 + 76 * k
            g.add(f.rect(70, y, [170, 125][k], 20, c, r=3), f.rect(70, y + 26, [190, 150][k], 20, soft, r=3))
        X0, X1, Y0, Y1 = 300, 490, 626, 766
        g.add(Line(f.P(X0, Y1), f.P(X1, Y1), stroke_color=INK, stroke_width=2.2),
              Line(f.P(X0, Y0), f.P(X0, Y1), stroke_color=INK, stroke_width=2.2))
        t = np.linspace(0, 1, 30)
        for r, c, lo in [(3, GREY, .35), (6, HL, .12)]:
            ys = lo + (1 - lo) * np.exp(-r * t)
            g.add(VMobject(stroke_color=c, stroke_width=5).set_points_smoothly(
                [f.P(X0 + 8 + (X1 - X0 - 16) * a, Y1 - 6 - (Y1 - Y0 - 12) * b) for a, b in zip(t, ys)]))
        return g

    def features(self):
        tall = self.tall_figure()
        wide = [m for m in self.mobjects if m is not self._caption]
        self.play(*[FadeOut(m) for m in wide], FadeOut(self._caption), FadeIn(tall), run_time=.7)
        self._caption = None
        title = WIDE.text("New in benchopt 1.10 & 1.11", 36, INK, 600).move_to([-1.9, 3.1, 0], aligned_edge=LEFT)
        self.play(FadeIn(title, shift=DOWN * .1), run_time=.35)
        items = [
            ("agent", "Your coding agent speaks benchopt",
             "Agent skills ship with benchopt\nand guide each task."),
            ("cluster", "Large campaigns, less overhead",
             "Grouped runs, data and models shared across runs,\nper-solver SLURM and GPU settings."),
            ("report", "A report you can shape",
             "Short labels, groups and tags of curves,\nplot styles, PDF and LaTeX export."),
            ("code", "Leaner benchmark code",
             "Inherited requirements and parameters, one-line\nskips, sweep every value with param=all."),
        ]
        for k, (icon, head, sub) in enumerate(items):
            y = 1.95 - 1.42 * k
            row = VGroup(self.icon(icon).scale(1.35).move_to([-1.5, y - .2, 0]),
                         WIDE.text(head, 29, INK, 600).move_to([-.85, y + .05, 0], aligned_edge=LEFT),
                         VGroup(*[WIDE.text(line, 20, MUTED) for line in sub.split("\n")])
                         .arrange(DOWN, buff=.07, aligned_edge=LEFT).move_to([-.85, y - .25, 0], aligned_edge=UP + LEFT))
            self.play(FadeIn(row, shift=LEFT * .3), run_time=.4)
            self.wait(1.05)

    def icon(self, name):
        s = dict(stroke_color=INK, stroke_width=3)
        if name == "agent":
            head = RoundedRectangle(width=.5, height=.38, corner_radius=.08, fill_color="#eceaf8", fill_opacity=1, **s)
            eyes = VGroup(Dot(LEFT * .1, radius=.04, color=INK), Dot(RIGHT * .1, radius=.04, color=INK))
            antenna = VGroup(Line(UP * .19, UP * .3, **s), Dot(UP * .33, radius=.035, color=ACC))
            return VGroup(head, eyes, antenna)
        if name == "cluster":
            return VGroup(*[RoundedRectangle(width=.15, height=.15, corner_radius=.03, stroke_width=0,
                                             fill_color=HL if (i + j) % 3 else "#7fbfa0", fill_opacity=1)
                            .move_to([(j - 1) * .19, (1 - i) * .19, 0]) for i in range(3) for j in range(3)])
        if name == "report":
            frame = RoundedRectangle(width=.56, height=.46, corner_radius=.06, **s)
            curves = VGroup(*[VMobject(stroke_color=c, stroke_width=3).set_points_smoothly(
                [[-.2 + .4 * t, .13 - .28 * (1 - np.exp(-r * t)) / (1 - np.exp(-r)), 0] for t in np.linspace(0, 1, 8)])
                for r, c in [(1.5, DATA), (3, HL), (6, ACC)]])
            return VGroup(frame, curves)
        return WIDE.text("{ }", 26, ACC, 600, mono=True)

    # ---- the closing line, under the features
    def close(self):
        end = VGroup(WIDE.text("pip install -U benchopt", 22, INK, mono=True),
                     WIDE.text("benchopt.github.io", 20, DATA, 500)).arrange(RIGHT, buff=.8).move_to([2.2, -3.55, 0])
        self.play(FadeIn(end, shift=UP * .1), run_time=.45)
        self.wait(2.0)
