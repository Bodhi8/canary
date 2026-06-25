"""
canary.ingest.cms
=================
CMS Medicare claims data connector.

Connects to the CMS Provider Summary by Type of Service public use file.
Billing pattern anomalies — high submitted charge / payment ratios,
unusual HCPCS code clustering, anomalous beneficiary counts — are the
primary signals for Medicare fraud network formation detection.

Status: Stub — implementation in progress.
See: https://github.com/Bodhi8/canary/issues/4

Note: Production fraud detection requires a CMS Data Use Agreement (DUA)
for access to the full claims file. The public use file provides sufficient
signal for network formation detection at the provider level.
"""
from canary.ingest.base import BaseStream, SignalRecord, StreamConfig
from typing import Generator
from loguru import logger

class CMSClaimsStream(BaseStream):
    def __init__(self, **kwargs):
        super().__init__(config=StreamConfig(source="cms", endpoint="https://data.cms.gov/provider-summary-by-type-of-service", update_frequency="quarterly"))
    def stream(self) -> Generator[SignalRecord, None, None]:
        logger.warning("[cms] CMSClaimsStream stub. See https://github.com/Bodhi8/canary/issues/4")
        return; yield
