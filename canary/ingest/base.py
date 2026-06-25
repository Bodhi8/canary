"""
canary.ingest.base
==================
Abstract base class for all signal ingestion connectors.

All connectors yield SignalRecord objects — the normalized unit of signal
that flows into the extraction and graph pipeline. The goal of the base
layer is domain agnosticism: a SignalRecord from arXiv looks identical
in structure to one from CMS claims or GDELT events.
"""

from __future__ import annotations

import abc
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Generator, Optional


@dataclass
class SignalRecord:
    """
    Normalized unit of signal from any ingestion source.

    All connectors produce SignalRecords regardless of source domain.
    The extraction pipeline (Layer 2) converts these into graph entities
    and relationships.

    Attributes
    ----------
    id : str
        Source-unique identifier (DOI, patent number, NPI+date, etc.)
    source : str
        Source system name ('arxiv', 'cms', 'gdelt', ...)
    domain : str
        Broad domain classification for routing to domain-specific processors
    timestamp : datetime
        Publication, filing, or event timestamp
    text : str
        Primary text content (abstract, claim text, event description, ...)
    structured : dict
        Source-specific structured fields (authors, NPI, HCPCS codes, ...)
    metadata : dict
        Provenance, ingestion timestamp, source URL, schema version
    """
    id: str
    source: str
    domain: str
    timestamp: datetime
    text: str
    structured: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class StreamConfig:
    """
    Configuration for a signal stream connector.

    Parameters
    ----------
    source : str
        Source system identifier
    endpoint : str
        API endpoint or data URL
    update_frequency : str
        How often to poll ('15min', 'hourly', 'daily', 'weekly', 'monthly')
    lookback_days : int
        Initial historical lookback on first run
    fields : list[str]
        Fields to request from the source API
    filters : dict
        Source-specific filter parameters
    """
    source: str
    endpoint: str
    update_frequency: str = "daily"
    lookback_days: int = 30
    fields: list[str] = field(default_factory=list)
    filters: dict[str, Any] = field(default_factory=dict)


class BaseStream(abc.ABC):
    """
    Abstract base class for all Canary signal ingestion connectors.

    Subclass this to add a new data source. The only required method
    is `stream()`, which should yield SignalRecord objects.

    Example
    -------
    class MyCustomStream(BaseStream):
        def __init__(self, api_key: str, lookback_days: int = 30):
            super().__init__(
                config=StreamConfig(
                    source='my_source',
                    endpoint='https://api.example.com/data',
                    lookback_days=lookback_days
                )
            )
            self.api_key = api_key

        def stream(self) -> Generator[SignalRecord, None, None]:
            for item in self._fetch():
                yield SignalRecord(
                    id=item['id'],
                    source='my_source',
                    domain='scientific_emergence',
                    timestamp=item['date'],
                    text=item['abstract'],
                    structured={'authors': item['authors']},
                )

        def _fetch(self):
            # implement API call
            ...
    """

    def __init__(self, config: StreamConfig):
        self.config = config
        self._last_ingested: Optional[datetime] = None

    @abc.abstractmethod
    def stream(self) -> Generator[SignalRecord, None, None]:
        """
        Yield SignalRecord objects from this source.

        Should respect `config.lookback_days` on first run and
        incremental updates on subsequent runs via `_last_ingested`.
        """
        ...

    def validate(self, record: SignalRecord) -> bool:
        """
        Optional validation hook. Return False to drop a record.
        Override in subclasses for source-specific validation.
        """
        return bool(record.id and record.timestamp and record.text)

    @property
    def source_name(self) -> str:
        return self.config.source

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"source='{self.config.source}', "
            f"frequency='{self.config.update_frequency}')"
        )
