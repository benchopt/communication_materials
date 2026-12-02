# Landing page figures

Generators for the two figures of the benchopt documentation landing page:

- **overview**: the three uses of a benchmark (research, competition, reference
  benchmark), what a benchopt benchmark holds, and what it produces.
- **example**: adding a method or a dataset to an existing benchmark, on four
  benchmarks (house prices, NanoGPT, time series foundation models, EEG/EMG
  challenge).

Each figure has a wide version and a vertical one for phones.

Run `./build.sh` to regenerate:

- `standalone/`: SVGs using the IBM Plex fonts in `fonts/`, for slides and
  posters.
- `web/`: the SVGs used by the documentation, with the font loaded from Google
  Fonts and dark mode, hover and tab styles.

The results shown in the example figure are in `data/`.
