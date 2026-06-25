"""
canary.ingest
=============
Signal ingestion connectors for all supported data sources.

Each connector implements BaseStream and yields normalized SignalRecord objects
into the knowledge graph pipeline.

Implemented
-----------
ArxivStream          scientific preprints (arXiv)
NIHReporterStream    NIH grant awards
USPTOStream          US patent filings
CMSClaimsStream      Medicare claims (CMS public use file)
GDELTStream          global event database
SECEdgarStream       SEC filings

Planned
-------
WIPOStream           international PCT patents
CNIPAStream          Chinese patent filings (CNIPA)
ClinicalTrialsStream clinical trial registrations
SAMGovStream         federal contract awards (DARPA, ARPA-E, NSF)
FDICStream           bank call reports
CDCWonderStream      public health surveillance

Custom Sources
--------------
Implement BaseStream to add any data source. See examples/custom_stream.py.
"""

from canary.ingest.base import BaseStream, SignalRecord, StreamConfig
from canary.ingest.arxiv import ArxivStream
from canary.ingest.nih import NIHReporterStream
from canary.ingest.patents import USPTOStream
from canary.ingest.cms import CMSClaimsStream
from canary.ingest.gdelt import GDELTStream
from canary.ingest.sec import SECEdgarStream

__all__ = [
    "BaseStream",
    "SignalRecord",
    "StreamConfig",
    "ArxivStream",
    "NIHReporterStream",
    "USPTOStream",
    "CMSClaimsStream",
    "GDELTStream",
    "SECEdgarStream",
]
