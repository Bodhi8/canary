# Contributing to Canary

Thank you for your interest in contributing. Canary is an open research project and all contributions are welcome — from new signal source connectors to domain calibration datasets to improved detection algorithms.

## Getting Started

```bash
git clone https://github.com/Bodhi8/canary
cd canary
pip install -e ".[dev]"
pre-commit install
```

## High-Priority Contribution Areas

### Signal Source Connectors (`canary/ingest/`)
Each stub connector in `canary/ingest/` has a corresponding GitHub issue. The most impactful connectors to implement:

| Connector | Issue | Difficulty |
|---|---|---|
| `USPTOStream` | #3 | Medium — PatentsView REST API |
| `CMSClaimsStream` | #4 | Medium — CSV/parquet download |
| `GDELTStream` | #5 | Medium — CSV + BigQuery |
| `SECEdgarStream` | #6 | Medium — EDGAR REST API |
| `WIPOStream` | #10 | Hard — international patent API |
| `CNIPAStream` | #11 | Hard — Chinese + translation |

To add a connector:
1. Create `canary/ingest/your_source.py`
2. Subclass `BaseStream`, implement `stream()` yielding `SignalRecord` objects
3. Add to `canary/ingest/__init__.py`
4. Add tests to `tests/test_ingest.py`
5. Add a notebook example to `notebooks/`

### Domain Calibration Datasets
The emergence scoring model is calibrated against historical labeled examples. We need labeled datasets for:
- Scientific emergence events (known paradigm shifts with dates)
- Medicare fraud network cases (OIG enforcement actions)
- Financial crisis precursors (pre-2008, pre-2020 signals)
- Geopolitical coalition formation events

See `data/schemas/` for the required format.

### Graph Backend (Neo4j)
Issue #8: Implement the production Neo4j backend for `KnowledgeGraph`. The NetworkX dev backend is functional but doesn't scale to production graph sizes.

### Extraction Pipeline
Issue #7: Implement the full NLP extraction pipeline using SciBERT + SPECTER2 + entity resolvers.

## Code Standards

- Python 3.10+ type hints throughout
- Docstrings on all public classes and methods (NumPy format)
- Tests for all new functionality (`pytest`)
- Black formatting (`black .`)
- Ruff linting (`ruff check .`)

## Pull Request Process

1. Fork the repo and create a branch: `git checkout -b feature/your-feature`
2. Write tests first (TDD preferred)
3. Implement the feature
4. Run the test suite: `pytest`
5. Run formatting: `black . && ruff check .`
6. Open a PR against `main` with a clear description

## Questions

Open an issue or start a discussion on GitHub. We're friendly.

---

*Canary is a [Vector1 Research](https://vector1.ai) project.*
