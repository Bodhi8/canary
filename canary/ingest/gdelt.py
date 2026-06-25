"""
canary.ingest.gdelt
===================
GDELT global event database connector.

GDELT monitors print, broadcast, and web news in 100+ languages, updated
every 15 minutes, with 250M+ events coded by actor, action, location, and
sentiment (Goldstein scale). It is the primary geopolitical signal source
for coalition formation and collective action detection.

Status: Stub — implementation in progress.
See: https://github.com/Bodhi8/canary/issues/5
"""
from canary.ingest.base import BaseStream, SignalRecord, StreamConfig
from typing import Generator
from loguru import logger

class GDELTStream(BaseStream):
    def __init__(self, **kwargs):
        super().__init__(config=StreamConfig(source="gdelt", endpoint="http://data.gdelt.org/", update_frequency="15min"))
    def stream(self) -> Generator[SignalRecord, None, None]:
        logger.warning("[gdelt] GDELTStream stub. See https://github.com/Bodhi8/canary/issues/5")
        return; yield
