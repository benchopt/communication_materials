# Benchopt 1.11 release (December 2026)

Release of benchopt 1.11, also presenting the features of 1.10.

## LinkedIn post

🚀 Ahead of NeurIPS and our TSFM tutorial, we just released benchopt 1.11!

benchopt lets you build a benchmark once (the data and the metrics) and run every method under the same conditions. Add a solver and it gets compared right away. Add a dataset and every solver runs on it.

With 1.10 and 1.11, it got a lot more powerful:

🤖 Your coding agent speaks benchopt: agent skills ship with the package and guide it through writing, running and analysing benchmarks.
⚡ Large campaigns with less overhead: grouped runs, data and models shared across runs, and per-solver SLURM and GPU settings.
📊 A report you can shape: short labels, groups and tags of curves, plot styles, and PDF and LaTeX export.
🧩 Leaner benchmark code: inherited requirements and parameters, one-line skips, and param=all to sweep every value.

pip install -U benchopt
Full changelog: https://benchopt.github.io/stable/whats_new.html

Thanks to all the contributors to these releases: Hippolyte Verninas, Bruno Aristimunha, Jad Yehya, Sagnik Pal, Mark Santos and Chen-Yang Su.

#MachineLearning #Benchmarking #OpenSource #NeurIPS

## Video

The video (27.7 s, 1080p) is rendered with [Manim](https://www.manim.community/)
from `release_video.py`, into `media/videos/release_video/1080p60/BenchoptRelease.mp4`.
`benchopt_1.11_thumbnail.png` is its last frame.

```bash
manim -qh release_video.py BenchoptRelease   # -ql for a quick preview
```

It builds the landing page figure "add your method or your data", from the
generator and the data in `landing_figures/`, switches it to the other example
benchmarks, then lists the new features next to the vertical figure.

The logo is rendered by a browser from
`sharedimages/svg/benchopt_logo_black_path.svg` into `logo/`, at the widths it
has on screen at 1080p: Manim's SVG import flattens its layered target, and
Manim scales images down without antialiasing. `fonts/` adds IBM Plex Mono to
the IBM Plex Sans fonts of `landing_figures/fonts`.
