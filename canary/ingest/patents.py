"""
canary.ingest.patents
=====================
USPTO patent filing connector.

Patent filings are one of Canary's strongest emergence signals — they are
filed before publication in most commercial research programs and represent
the moment a finding is considered sufficiently novel to protect.

The velocity of patent filing in a concept cluster — not the raw volume,
but the rate of change — is a primary indicator of impending industrial
application and a leading signal of scientific emergence.

Status: Stub — implementation in progress.
See: https://github.com/Bodhi8/canary/issues/3
"""

from canary.ingest.base import BaseStream, SignalRecord, StreamConfig
from typing import Generator
from loguru import logger


class USPTOStream(BaseStream):
    """
    Ingests USPTO patent applications as SignalRecords.

    Planned fields: title, abstract, claims (independent), inventors,
    assignee, CPC classification codes, citations, filing date.

    API: https://api.patentsview.org/patents/query
    """

    def __init__(self, lookback_days: int = 30, **kwargs):
        super().__init__(
            config=StreamConfig(
                source="uspto",
                endpoint="https://api.patentsview.org/patents/query",
                update_frequency="weekly",
                lookback_days=lookback_days,
            )
        )

    def stream(self) -> Generator[SignalRecord, None, None]:
        logger.warning(
            "[uspto] USPTOStream is not yet implemented. "
            "See https://github.com/Bodhi8/canary/issues/3 to contribute."
        )
        return
        yield  # make this a generator
