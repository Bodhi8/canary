"""
canary.ingest.nih
=================
Signal ingestion connector for NIH Reporter grant awards.

NIH Reporter provides the full database of NIH-funded research grants,
contracts, and cooperative agreements. Funding convergence — multiple
independent agencies beginning to fund the same concept cluster within
a narrow time window — is one of Canary's strongest emergence signals.

A DARPA award in the same concept cluster as an NIH grant and an NSF
award within an 8-week window is a very high-confidence emergence signal.

API Reference
-------------
https://api.reporter.nih.gov/
Rate limit: 30 requests/minute. Connector implements throttling.

Example
-------
>>> from canary.ingest import NIHReporterStream
>>> stream = NIHReporterStream(lookback_days=90)
>>> for record in stream.stream():
...     print(record.structured['funding_amount'], record.text[:60])
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone
from typing import Generator

import httpx
from loguru import logger

from canary.ingest.base import BaseStream, SignalRecord, StreamConfig


class NIHReporterStream(BaseStream):
    """
    Ingests NIH Reporter grant awards as SignalRecords.

    Each grant becomes a SignalRecord with:
    - text: project title + abstract (concatenated)
    - structured: PI names, organization, funding amount, project terms, agency
    - metadata: project number, fiscal year, project dates
    """

    BASE_URL = "https://api.reporter.nih.gov/v2/projects/search"
    PAGE_SIZE = 500
    RATE_LIMIT_SLEEP = 2.0

    def __init__(self, lookback_days: int = 90):
        super().__init__(
            config=StreamConfig(
                source="nih_reporter",
                endpoint=self.BASE_URL,
                update_frequency="weekly",
                lookback_days=lookback_days,
                fields=["project_num", "project_title", "abstract_text",
                        "pi_names", "org_name", "award_amount",
                        "project_start_date", "project_terms",
                        "agency_ic_fundings"],
            )
        )

    def stream(self) -> Generator[SignalRecord, None, None]:
        """Yield SignalRecord for each NIH grant awarded in the lookback window."""
        since = datetime.now(timezone.utc) - timedelta(days=self.config.lookback_days)
        since_str = since.strftime("%Y-%m-%d")

        logger.info(f"[nih] Fetching grants since {since_str}")

        offset = 0
        while True:
            payload = {
                "criteria": {
                    "project_start_date": {
                        "from_date": since_str,
                        "to_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                    }
                },
                "offset": offset,
                "limit": self.PAGE_SIZE,
                "sort_field": "project_start_date",
                "sort_order": "desc",
            }

            try:
                response = httpx.post(
                    self.BASE_URL,
                    json=payload,
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()
            except (httpx.HTTPError, ValueError) as e:
                logger.warning(f"[nih] API error: {e}")
                break

            results = data.get("results", [])
            if not results:
                break

            for grant in results:
                record = self._grant_to_record(grant)
                if record and self.validate(record):
                    yield record

            total = data.get("meta", {}).get("total", 0)
            offset += self.PAGE_SIZE

            if offset >= total:
                break

            time.sleep(self.RATE_LIMIT_SLEEP)

    def _grant_to_record(self, grant: dict) -> SignalRecord | None:
        """Convert NIH Reporter grant JSON to SignalRecord."""
        project_num = grant.get("project_num", "")
        if not project_num:
            return None

        title = grant.get("project_title", "").strip()
        abstract = grant.get("abstract_text", "").strip()

        start_date = self._parse_date(grant.get("project_start_date", ""))

        # PI names
        pi_names = [
            f"{p.get('first_name', '')} {p.get('last_name', '')}".strip()
            for p in grant.get("principal_investigators", [])
        ]

        # Agency codes
        agency_fundings = grant.get("agency_ic_fundings", [])
        agencies = [a.get("abbreviation", "") for a in agency_fundings]
        total_funding = sum(a.get("total_cost", 0) for a in agency_fundings)

        # Terms (MeSH-like topic tags)
        terms = grant.get("terms", "")
        term_list = [t.strip() for t in terms.split(";") if t.strip()]

        return SignalRecord(
            id=f"nih:{project_num}",
            source="nih_reporter",
            domain="scientific_emergence",
            timestamp=start_date or datetime.now(timezone.utc),
            text=f"{title}. {abstract}",
            structured={
                "project_num": project_num,
                "title": title,
                "abstract": abstract,
                "pi_names": pi_names,
                "org_name": grant.get("organization", {}).get("org_name", ""),
                "org_city": grant.get("organization", {}).get("org_city", ""),
                "org_country": grant.get("organization", {}).get("org_country", "US"),
                "funding_amount": total_funding,
                "agencies": agencies,
                "terms": term_list,
                "fiscal_year": grant.get("fiscal_year"),
            },
            metadata={
                "source_url": f"https://reporter.nih.gov/project-details/{project_num}",
                "ingested_at": datetime.now(timezone.utc).isoformat(),
            },
        )

    @staticmethod
    def _parse_date(date_str: str) -> datetime | None:
        if not date_str:
            return None
        for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d", "%m/%d/%Y"):
            try:
                return datetime.strptime(date_str[:10], fmt[:8]).replace(
                    tzinfo=timezone.utc
                )
            except ValueError:
                continue
        return None
