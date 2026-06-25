"""
canary.ingest.arxiv
===================
Signal ingestion connector for arXiv preprints.

arXiv publishes ~3,000 new papers per day across all categories and is
the primary signal source for scientific emergence detection. Papers are
available via the arXiv API typically within hours of submission.

Configuration
-------------
categories : list[str]
    arXiv category codes to monitor. Defaults to broad science coverage.
    Examples: ['cs.AI', 'cs.LG', 'q-bio', 'quant-ph', 'cond-mat', 'eess']
lookback_days : int
    Number of days of historical papers to fetch on first run. Default 30.
max_results_per_query : int
    arXiv API page size. Default 100 (API max is 2000 but throttled).

API Reference
-------------
https://arxiv.org/help/api/user-manual
Rate limit: ~3 requests/second. Connector implements polite throttling.

Example
-------
>>> from canary.ingest import ArxivStream
>>> stream = ArxivStream(
...     categories=['cs.AI', 'q-bio.BM'],
...     lookback_days=7
... )
>>> for record in stream.stream():
...     print(record.id, record.timestamp, record.text[:80])
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone
from typing import Generator
from urllib.parse import urlencode

import feedparser
import httpx
from loguru import logger

from canary.ingest.base import BaseStream, SignalRecord, StreamConfig

# Default categories: broad cross-domain coverage
DEFAULT_CATEGORIES = [
    "cs.AI", "cs.LG", "cs.CL", "cs.CV",          # AI / ML / NLP / Vision
    "quant-ph", "cond-mat.mtrl-sci",               # Quantum / Materials
    "q-bio.BM", "q-bio.GN", "q-bio.NC",           # Biology / Genomics / Neuro
    "eess.SP", "eess.SY",                          # Signal processing / Systems
    "math.ST", "stat.ML",                          # Statistics / ML Theory
    "physics.app-ph",                              # Applied physics
]


class ArxivStream(BaseStream):
    """
    Ingests arXiv preprints as SignalRecords.

    Each paper becomes a SignalRecord with:
    - text: title + abstract (concatenated)
    - structured: authors, categories, arxiv_id, doi (if available)
    - metadata: submission date, primary category, source URL
    """

    BASE_URL = "http://export.arxiv.org/api/query"
    RATE_LIMIT_SLEEP = 3.0  # seconds between requests (polite)

    def __init__(
        self,
        categories: list[str] | None = None,
        lookback_days: int = 30,
        max_results_per_query: int = 100,
    ):
        super().__init__(
            config=StreamConfig(
                source="arxiv",
                endpoint=self.BASE_URL,
                update_frequency="hourly",
                lookback_days=lookback_days,
                fields=["title", "abstract", "authors", "categories",
                        "arxiv_id", "doi", "submitted_date"],
            )
        )
        self.categories = categories or DEFAULT_CATEGORIES
        self.max_results = max_results_per_query

    def stream(self) -> Generator[SignalRecord, None, None]:
        """Yield SignalRecord for each arXiv paper in the configured categories."""
        since = datetime.now(timezone.utc) - timedelta(days=self.config.lookback_days)

        for category in self.categories:
            logger.info(f"[arxiv] Fetching category={category} since={since.date()}")
            yield from self._fetch_category(category, since)
            time.sleep(self.RATE_LIMIT_SLEEP)

    def _fetch_category(
        self,
        category: str,
        since: datetime,
        start: int = 0,
    ) -> Generator[SignalRecord, None, None]:
        """Paginate through arXiv API results for a single category."""
        while True:
            params = {
                "search_query": f"cat:{category}",
                "start": start,
                "max_results": self.max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }

            try:
                response = httpx.get(
                    self.BASE_URL,
                    params=params,
                    timeout=30.0,
                )
                response.raise_for_status()
            except httpx.HTTPError as e:
                logger.warning(f"[arxiv] HTTP error for {category}: {e}")
                break

            feed = feedparser.parse(response.text)
            entries = feed.get("entries", [])

            if not entries:
                break

            for entry in entries:
                submitted = self._parse_date(entry.get("published", ""))

                if submitted and submitted < since:
                    return  # Past our lookback window — stop pagination

                record = self._entry_to_record(entry, submitted)
                if record and self.validate(record):
                    yield record

            if len(entries) < self.max_results:
                break  # Last page

            start += self.max_results
            time.sleep(self.RATE_LIMIT_SLEEP)

    def _entry_to_record(
        self, entry: dict, submitted: datetime | None
    ) -> SignalRecord | None:
        """Convert a feedparser entry to a SignalRecord."""
        arxiv_id = entry.get("id", "").split("/abs/")[-1].strip()
        if not arxiv_id:
            return None

        title = entry.get("title", "").replace("\n", " ").strip()
        summary = entry.get("summary", "").replace("\n", " ").strip()

        authors = [
            a.get("name", "") for a in entry.get("authors", [])
        ]
        categories = [
            t.get("term", "") for t in entry.get("tags", [])
        ]

        return SignalRecord(
            id=f"arxiv:{arxiv_id}",
            source="arxiv",
            domain="scientific_emergence",
            timestamp=submitted or datetime.now(timezone.utc),
            text=f"{title}. {summary}",
            structured={
                "arxiv_id": arxiv_id,
                "title": title,
                "abstract": summary,
                "authors": authors,
                "categories": categories,
                "doi": entry.get("arxiv_doi", ""),
                "primary_category": categories[0] if categories else "",
            },
            metadata={
                "source_url": f"https://arxiv.org/abs/{arxiv_id}",
                "ingested_at": datetime.now(timezone.utc).isoformat(),
            },
        )

    @staticmethod
    def _parse_date(date_str: str) -> datetime | None:
        """Parse arXiv date string to UTC datetime."""
        if not date_str:
            return None
        try:
            return datetime.strptime(
                date_str, "%Y-%m-%dT%H:%M:%SZ"
            ).replace(tzinfo=timezone.utc)
        except ValueError:
            return None
