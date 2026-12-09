# Canary 🕯️

**Universal Emergence Detection for Complex Adaptive Systems**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Vector1 Research](https://img.shields.io/badge/research-Vector1-black.svg)](https://vector1.ai)

---

Canary is an open-source framework for detecting emergence in complex adaptive systems before conventional monitoring registers it. It monitors the full spectrum of public signals — scientific preprints, patent filings, federal grants, economic data, geopolitical events, public health records — and surfaces structural precursors of significant state change across any domain.

The theoretical foundation is physics. The phenomena Canary monitors — fraud network formation, scientific paradigm shifts, economic dislocations, geopolitical collective emergence — are all instances of **phase transitions in complex systems**. They exhibit the same critical slowing down, the same power-law signatures, the same dissipative structure formation, and the same multi-scale anomaly patterns that physical phase transitions do. This is not metaphor. It is the mathematical framework that makes a universal architecture possible.

> *"The most dangerous developments are not the ones that arrive loudly. They are the ones that were always visible in the data — and nobody was watching."*

---

## What Canary Detects

| Domain | What It Finds | Physics Mechanism |
|---|---|---|
| **Fraud networks** | Medicare/insurance fraud rings as they form | Phase transition in billing network topology |
| **Scientific emergence** | Paradigm shifts, cross-domain breakthroughs | Order parameter growth in citation graph |
| **Economic dislocations** | Financial contagion, systemic risk buildup | Percolation transition in correlation matrix |
| **Geopolitical collectives** | Coalition formation, movement emergence | Symmetry breaking in actor coordination |
| **Public health** | Outbreak precursors before case count rises | Spreading transition, R(t) estimation |
| **Technology ecosystems** | New fields forming, competitive gaps vs. China/EU | Cluster nucleation in innovation graph |

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│  LAYER 6: ANALYST INTERFACE                                             │
│  Domain Consoles · Alert Queue · Dashboards · Case Management           │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 5: EMERGENCE SCORING                                             │
│  Universal Emergence Quotient · Order Parameter Tracking                │
│  Domain-Calibrated Weights · Alert Tiering                              │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 4: PHYSICS-GROUNDED ANOMALY DETECTION                           │
│  Critical Slowing Down · Transfer Entropy · Power Law Deviation         │
│  Multi-Resolution Analysis · Dissipative Structure Detection            │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 3: KNOWLEDGE GRAPH ENGINE                                        │
│  Entity Resolution · Community Detection · Topology Evolution           │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 2: SIGNAL EXTRACTION                                             │
│  NLP Pipeline · Entity Recognition · Embedding Generation               │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 1: SIGNAL INGESTION                                              │
│  arXiv · Patents · NIH · CMS · SEC · GDELT · WHO · Census · ...        │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Quickstart

```bash
pip install "canary-emergence[detect] @ git+https://github.com/Bodhi8/canary"
python examples/quickstart.py      # from a checkout; runs offline in a few seconds
```

```python
import numpy as np, pandas as pd
from canary.detection import PhysicsSignalDetector
from canary.scoring import EmergenceSignals, UniversalEmergenceScorer

# A series drifting toward a tipping point, and event sizes with a heavy tail
series = pd.Series(my_values, index=my_hourly_timestamps)
physics = PhysicsSignalDetector().compute(timeseries=series, event_magnitudes=my_event_sizes)

signals = EmergenceSignals(physics_signal_score=physics.physics_signal_score,
                           internal_density_delta=0.7, cross_domain_bridge=0.1,
                           topology_match_score=0.6)
result = UniversalEmergenceScorer(domain="fraud_detection").compute_eq(signals)
print(result.emergence_quotient, result.alert_tier.value, result.dominant_signals)
```

`examples/quickstart.py` is the complete, runnable version on synthetic data.

### Status

The physics detectors (critical slowing down, transfer entropy, power-law deviation,
multi-resolution anomalies) and the Emergence Quotient scorer are implemented and tested.
The live ingestion streams are implemented. Knowledge-graph clustering
(`KnowledgeGraph.get_clusters`) and the Neo4j backend are not implemented yet; see issues
#8 and #9.

---

## Installation

Canary is not on PyPI yet. Install from GitHub:

```bash
pip install "git+https://github.com/Bodhi8/canary"                       # core
pip install "canary-emergence[detect,ingest] @ git+https://github.com/Bodhi8/canary"
```

| Extra | Adds | Use it for |
|---|---|---|
| `detect` | ruptures, powerlaw | Better change-point and power-law fits (detectors fall back without them) |
| `ingest` | httpx, feedparser | Live arXiv, NIH RePORTER and other streams |
| `notebooks` | Jupyter, matplotlib, plotly | The example notebooks |
| `dev` | pytest, ruff, mypy | Running the tests |

From a checkout:

```bash
git clone https://github.com/Bodhi8/canary
cd canary
pip install -e ".[detect,ingest,dev]"
pytest
```

---

## Example Notebooks

| Notebook | Domain | Description |
|---|---|---|
| [`01_scientific_emergence.ipynb`](notebooks/01_scientific_emergence.ipynb) | Science | Detect emerging research clusters from arXiv |
| [`02_medicare_fraud_detection.ipynb`](notebooks/02_medicare_fraud_detection.ipynb) | Fraud | Identify billing network formation in CMS data |
| [`03_economic_dislocation.ipynb`](notebooks/03_economic_dislocation.ipynb) | Economics | Monitor systemic risk signals in financial data |
| [`04_geopolitical_collective.ipynb`](notebooks/04_geopolitical_collective.ipynb) | Geopolitics | Track coalition formation in GDELT event data |
| [`05_physics_signals_tutorial.ipynb`](notebooks/05_physics_signals_tutorial.ipynb) | All | Deep dive: CSD, transfer entropy, power laws |
| [`06_custom_domain.ipynb`](notebooks/06_custom_domain.ipynb) | Custom | Add your own signal sources and domain config |
| [`07_competitive_intelligence.ipynb`](notebooks/07_competitive_intelligence.ipynb) | Science | US vs. China patent velocity and gap analysis |

---

## Module Structure

```
canary/
├── ingest/          Signal ingestion connectors (arXiv, CMS, GDELT, ...)
├── extraction/      NLP pipeline, entity recognition, embedding
├── graph/           Knowledge graph engine, community detection
├── detection/       Physics-grounded anomaly detection
├── scoring/         Universal Emergence Quotient computation
└── interface/       Alert formatting, dashboard export, case management
```

---

## The Physics

Canary's detection layer is grounded in four physical phenomena that precede phase transitions in complex systems:

**Critical Slowing Down** — As a system approaches a critical transition, its relaxation time diverges. Observable as rising AR(1) autocorrelation and rising variance in signal time series. The earliest detectable precursor, sometimes appearing years before the transition itself. *(Scheffer et al., Nature 2009)*

**Transfer Entropy** — Measures directed information flow between actors in a network. Emergent structures (fraud rings, coalitions, movements) are dissipative structures maintained by concentrated internal information flow. Rising internal/external TE ratio is the dissipative structure signature. *(Schreiber, PRL 2000)*

**Power Law Deviation** — Complex systems near criticality produce power-law distributed event sizes. Deviation from the power law — excess in the tail — signals the system is generating anomalously large events, a precursor to phase transition. *(Bak, Tang & Wiesenfeld, PRL 1987)*

**Multi-Scale Anomaly** — Near critical transitions, anomalies appear simultaneously across temporal scales (daily, weekly, monthly). This scale invariance is a renormalization group signature of criticality, not statistical coincidence. *(Wilson, 1979)*

---

## Supported Signal Sources

### Currently Implemented
- `ArxivStream` — scientific preprints
- `NIHReporterStream` — NIH grant awards
- `USPTOStream` — US patent filings
- `CMSClaimsStream` — Medicare claims data (public use file)
- `GDELTStream` — global event database
- `SECEdgarStream` — SEC filings (8-K, 10-K, Form 4)

### Planned
- `WIPOStream` — international PCT patents
- `CNIPAStream` — Chinese patent filings
- `ClinicalTrialsStream` — clinical trial registrations
- `SAMGovStream` — federal contract awards (DARPA, ARPA-E)
- `FDICStream` — bank call reports
- `CDCWonderStream` — public health surveillance

### Custom Sources
Any data source can be integrated by implementing the `BaseStream` interface. See [`examples/custom_stream.py`](examples/custom_stream.py) and [`notebooks/06_custom_domain.ipynb`](notebooks/06_custom_domain.ipynb).

---

## Configuration

```python
# canary_config.yaml
graph:
  backend: neo4j              # neo4j | networkx (dev only)
  uri: bolt://localhost:7687
  database: canary

detection:
  csd_window_size: 20         # weeks for CSD rolling window
  te_lag: 1
  power_law_min_n: 50         # min observations for PL fit
  multi_res_resolutions:
    - 1H
    - 1D
    - 7D
    - 30D
    - 90D

scoring:
  alert_thresholds:
    CRITICAL: 0.82
    HIGH: 0.67
    MODERATE: 0.48
    WATCH: 0.30

domains:
  - scientific_emergence
  - fraud_detection
  - economic_dislocation
  - geopolitical_collective
  - public_health
```

---

## Contributing

Canary is actively developed and welcomes contributions. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for guidelines.

**High-priority contribution areas:**
- New signal source connectors (see `canary/ingest/`)
- Domain calibration datasets (labeled historical emergence events)
- Graph backend implementations (Amazon Neptune, TigerGraph)
- Visualization and dashboard components
- Domain-specific detection modules

**Good first issues** are labeled [`good-first-issue`](https://github.com/Bodhi8/canary/issues?q=label%3Agood-first-issue) in the issue tracker.

---

## Research Background

Canary is a research project from [Vector1 Research](https://vector1.ai). The full technical paper is available in [`docs/canary_architecture_paper.md`](docs/canary_architecture_paper.md).

**Cite this work:**
```bibtex
@software{curry2026canary,
  author = {Curry, Brian},
  title = {Canary: Universal Emergence Detection for Complex Adaptive Systems},
  year = {2026},
  publisher = {GitHub},
  url = {https://github.com/Bodhi8/canary}
}
```

---

## License

MIT License — see [`LICENSE`](LICENSE) for details.

---

*Built by [Brian Curry](https://vector1.ai) at Vector1 Research · Kansas City, MO*
