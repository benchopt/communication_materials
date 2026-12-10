# Benchopt 1.11 release (December 2026)

Release of benchopt 1.11, also presenting the features of 1.10.

## LinkedIn post

🚀 Ahead of NeurIPS and our TSFM tutorial, 𝘄𝗲 𝗷𝘂𝘀𝘁 𝗿𝗲𝗹𝗲𝗮𝘀𝗲𝗱 𝗯𝗲𝗻𝗰𝗵𝗼𝗽𝘁 𝟭.𝟭𝟭!

benchopt lets you build a benchmark once (the data and the metrics) and run every method under the same conditions. Add a solver and it gets compared right away. Add a dataset and every solver runs on it.

With 1.10 and 1.11, it got a lot more powerful:

🤖 𝗬𝗼𝘂𝗿 𝗰𝗼𝗱𝗶𝗻𝗴 𝗮𝗴𝗲𝗻𝘁 𝘀𝗽𝗲𝗮𝗸𝘀 𝗯𝗲𝗻𝗰𝗵𝗼𝗽𝘁: agent skills ship with the package and guide it through writing, running and analysing benchmarks.
⚡ 𝗟𝗮𝗿𝗴𝗲 𝗰𝗮𝗺𝗽𝗮𝗶𝗴𝗻𝘀 𝘄𝗶𝘁𝗵 𝗹𝗲𝘀𝘀 𝗼𝘃𝗲𝗿𝗵𝗲𝗮𝗱: grouped runs, data and models shared across runs, and per-solver SLURM and GPU settings.
📊 𝗔 𝗿𝗲𝗽𝗼𝗿𝘁 𝘆𝗼𝘂 𝗰𝗮𝗻 𝘀𝗵𝗮𝗽𝗲: short labels, groups and tags of curves, plot styles, and PDF and LaTeX export.
🧩 𝗟𝗲𝗮𝗻𝗲𝗿 𝗯𝗲𝗻𝗰𝗵𝗺𝗮𝗿𝗸 𝗰𝗼𝗱𝗲: inherited requirements and parameters, one-line skips, and param=all to sweep every value.

pip install -U benchopt
Full changelog: https://benchopt.github.io/stable/whats_new.html

Thanks to all the contributors to these releases: Hippolyte Verninas, Bruno Aristimunha, Jad Yehya, Sagnik Pal, Mark Santos and Chen-Yang Su.

#MachineLearning #Benchmarking #OpenSource #NeurIPS

## Video

The video (27.7 s, 1080p) is rendered with [Manim](https://www.manim.community/)
from `release_video.py`, into `media/videos/release_video/1080p60/BenchoptRelease.mp4`.
`benchopt_1.11_thumbnail.png` is its first frame, the catch phrase.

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
