"""
Canary: Universal Emergence Detection for Complex Adaptive Systems

A framework for detecting phase transitions in complex adaptive systems
before conventional monitoring registers them.

Built on the physics of:
- Critical slowing down (Scheffer et al., Nature 2009)
- Transfer entropy / dissipative structures (Schreiber, PRL 2000)
- Self-organized criticality / power laws (Bak et al., PRL 1987)
- Multi-scale renormalization signatures (Wilson, 1979)

Example:
    >>> from canary.ingest import ArxivStream
    >>> from canary.graph import KnowledgeGraph
    >>> from canary.detection import PhysicsSignalDetector
    >>> from canary.scoring import UniversalEmergenceScorer
    >>>
    >>> graph = KnowledgeGraph()
    >>> graph.ingest(ArxivStream(categories=['cs.AI'], lookback_days=30))
    >>> detector = PhysicsSignalDetector()
    >>> scorer = UniversalEmergenceScorer(domain='scientific_emergence')
"""

__version__ = "0.1.0"
__author__ = "Brian Curry"
__email__ = "brian@vector1.ai"
__license__ = "MIT"

from canary.graph import KnowledgeGraph
from canary.detection import PhysicsSignalDetector
from canary.scoring import UniversalEmergenceScorer, EmergenceSignals, AlertTier

__all__ = [
    "KnowledgeGraph",
    "PhysicsSignalDetector",
    "UniversalEmergenceScorer",
    "EmergenceSignals",
    "AlertTier",
]
