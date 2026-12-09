# Changelog

## Unreleased

- Install fixed: the build backend was `setuptools.backends.legacy`, which does not exist,
  so `pip install` failed from any source. It is now `setuptools.build_meta`. Removed the
  `canary` console script, which pointed at a `canary.cli` module that does not exist.
- Dependencies cut to what the code imports: numpy, pandas, scipy, scikit-learn, networkx
  and loguru. ruptures and powerlaw move to a `detect` extra, httpx and feedparser to an
  `ingest` extra. spaCy, transformers, torch, sentence-transformers, Neo4j, cdlib,
  pyinform, statsmodels, Kafka, pydantic and others were listed but never imported, and
  are dropped until code uses them.
- `PowerLawDeviationDetector` with `powerlaw` installed: every fit failed silently because
  it called `Power_Law.sf`, which does not exist. It now uses `ccdf`, scaled by the share
  of values above `xmin`, and reports no excess when the tail threshold sits below `xmin`.
- `MultiResolutionAnomalyDetector`: with ruptures installed, change points were never
  reported, because ruptures always ends its list with `n` and the code checked
  `breakpoints[-1] != n`. Change points now use a mean-shift model with a BIC-style
  penalty and `jump=1`. The rolling z-score now compares the recent points with a baseline
  window that ends before them, so a sustained shift cannot hide in its own baseline. On
  50 seeds, a 5-sigma shift over the last 100 hours is flagged 50 times out of 50; pure
  noise is flagged 4 times out of 50.
- `UniversalEmergenceScorer`: in the fraud domain a high cross-domain bridge now counts
  against emergence (the scorer uses 1 minus the value), matching the documented intent
  that fraud rings hide rather than bridge. Previously it only had a lower positive
  weight.
- `CriticalSlowingDownDetector` returns a Python `bool`, not `numpy.bool_`.
- New `examples/quickstart.py`, which runs offline; the README quickstart no longer
  depends on `KnowledgeGraph.get_clusters`, which is still a stub.
- CI on Python 3.10 to 3.13, plus a run without the `detect` extra.
- README: install from GitHub (Canary is not on PyPI), a table of extras, and a status note.
