"""
canary.ingest.sec
=================
SEC EDGAR filing connector.

Material event disclosures (8-K), annual reports (10-K), and insider
transaction filings (Form 4) provide economic emergence signals including
unusual clustering of material events, abnormal insider transaction
patterns, and novel entity formation patterns.

Status: Stub — implementation in progress.
See: https://github.com/Bodhi8/canary/issues/6
"""
from canary.ingest.base import BaseStream, SignalRecord, StreamConfig
from typing import Generator
from loguru import logger

class SECEdgarStream(BaseStream):
    def __init__(self, **kwargs):
        super().__init__(config=StreamConfig(source="sec_edgar", endpoint="https://data.sec.gov/submissions/", update_frequency="daily"))
    def stream(self) -> Generator[SignalRecord, None, None]:
        logger.warning("[sec] SECEdgarStream stub. See https://github.com/Bodhi8/canary/issues/6")
        return; yield
