"""
canary.scoring
==============
Universal Emergence Quotient (EQ) computation.

The EQ is a composite score combining physics-derived signals (PSS from
the detection layer) with network formation signals from the graph layer,
calibrated by domain-specific weights.

Alert Tiers
-----------
CRITICAL  EQ >= 0.82  Immediate expert review required
HIGH      EQ >= 0.67  Priority review within 24 hours
MODERATE  EQ >= 0.48  Review within 1 week
WATCH     EQ >= 0.30  Monitor — add to watchlist
BACKGROUND EQ < 0.30  Normal system state
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class AlertTier(str, Enum):
    CRITICAL   = "CRITICAL"
    HIGH       = "HIGH"
    MODERATE   = "MODERATE"
    WATCH      = "WATCH"
    BACKGROUND = "BACKGROUND"


@dataclass
class EmergenceSignals:
    """
    Input signals for the Universal Emergence Quotient computation.

    Physics signals come from PhysicsSignalDetector (canary.detection).
    Network signals come from the KnowledgeGraph layer (canary.graph).

    All values are normalized to [0, 1].
    """
    # Physics-derived (from PhysicsSignalDetector)
    physics_signal_score: float = 0.0

    # Network formation (from KnowledgeGraph)
    network_growth_rate: float = 0.0       # community size velocity
    internal_density_delta: float = 0.0   # edge density acceleration
    cross_domain_bridge: float = 0.0      # inter-community connection density
    spread_velocity: float = 0.0          # geographic / institutional spread
    external_reference_rate: float = 0.0  # citations, patent refs, media

    # Topology match
    topology_match_score: float = 0.0
    topology_type: Optional[str] = None


@dataclass
class EmergenceResult:
    """Output of the Universal Emergence Quotient computation."""
    emergence_quotient: float
    alert_tier: AlertTier
    domain: str
    base_score: float
    calibration_multiplier: float
    dominant_signals: list[str]
    topology_type: Optional[str]
    signal_breakdown: dict[str, float] = field(default_factory=dict)


class UniversalEmergenceScorer:
    """
    Computes the Universal Emergence Quotient (EQ) for a monitored cluster.

    The EQ combines physics-derived and network-derived signals with
    domain-specific calibration weights. Calibrations are derived from
    empirical analysis of historical emergence events across domains.

    Parameters
    ----------
    domain : str
        Domain for calibration weights. One of:
        'scientific_emergence', 'fraud_detection', 'economic_dislocation',
        'geopolitical_collective', 'public_health'.

    Example
    -------
    >>> from canary.scoring import UniversalEmergenceScorer, EmergenceSignals
    >>> scorer = UniversalEmergenceScorer(domain='fraud_detection')
    >>> signals = EmergenceSignals(
    ...     physics_signal_score=0.72,
    ...     network_growth_rate=0.65,
    ...     internal_density_delta=0.80,
    ...     cross_domain_bridge=0.20,
    ...     spread_velocity=0.45,
    ...     external_reference_rate=0.30,
    ...     topology_match_score=0.70,
    ...     topology_type='fraud_ring_formation',
    ... )
    >>> result = scorer.compute_eq(signals)
    >>> print(f"EQ: {result.emergence_quotient:.3f} [{result.alert_tier}]")
    """

    BASE_WEIGHTS: dict[str, float] = {
        "physics_signal_score":    0.25,
        "network_growth_rate":     0.15,
        "internal_density_delta":  0.12,
        "cross_domain_bridge":     0.13,
        "spread_velocity":         0.11,
        "external_reference_rate": 0.12,
        "topology_match_score":    0.12,
    }

    DOMAIN_CALIBRATIONS: dict[str, dict[str, float]] = {
        "fraud_detection": {
            "physics_signal_score":    1.3,
            "internal_density_delta":  1.5,
            "cross_domain_bridge":     0.5,  # fraud rings don't bridge — they hide
            "topology_match_score":    1.3,
        },
        "scientific_emergence": {
            "cross_domain_bridge":     1.6,  # inter-domain synthesis is key signal
            "external_reference_rate": 1.4,
            "spread_velocity":         1.3,
        },
        "geopolitical_collective": {
            "spread_velocity":         1.5,
            "network_growth_rate":     1.3,
            "physics_signal_score":    1.2,
        },
        "economic_dislocation": {
            "physics_signal_score":    1.6,  # CSD strongest in financial systems
            "cross_domain_bridge":     1.3,  # contagion = cross-sector spread
            "topology_match_score":    1.2,
        },
        "public_health": {
            "spread_velocity":         1.8,  # geographic spread is the primary signal
            "physics_signal_score":    1.4,
            "external_reference_rate": 1.2,
        },
    }

    # Signals that count against emergence in a domain: the scorer uses
    # 1 - value for them. Fraud rings stay inside their own network rather than
    # bridging to others, so a high cross-domain bridge is evidence against a ring.
    INVERTED_SIGNALS: dict[str, frozenset[str]] = {
        "fraud_detection": frozenset({"cross_domain_bridge"}),
    }

    ALERT_THRESHOLDS: dict[str, float] = {
        "CRITICAL":   0.82,
        "HIGH":       0.67,
        "MODERATE":   0.48,
        "WATCH":      0.30,
    }

    def __init__(self, domain: str = "scientific_emergence"):
        if domain not in self.DOMAIN_CALIBRATIONS and domain != "default":
            raise ValueError(
                f"Unknown domain '{domain}'. "
                f"Choose from: {list(self.DOMAIN_CALIBRATIONS.keys())}"
            )
        self.domain = domain
        self.calibration = self.DOMAIN_CALIBRATIONS.get(domain, {})

    def compute_eq(self, signals: EmergenceSignals) -> EmergenceResult:
        """
        Compute the Universal Emergence Quotient for a set of signals.

        Parameters
        ----------
        signals : EmergenceSignals
            Input signal values, all normalized to [0, 1].

        Returns
        -------
        EmergenceResult
            EQ score, alert tier, and diagnostic breakdown.
        """
        signal_values = {
            "physics_signal_score":    signals.physics_signal_score,
            "network_growth_rate":     signals.network_growth_rate,
            "internal_density_delta":  signals.internal_density_delta,
            "cross_domain_bridge":     signals.cross_domain_bridge,
            "spread_velocity":         signals.spread_velocity,
            "external_reference_rate": signals.external_reference_rate,
            "topology_match_score":    signals.topology_match_score,
        }

        # Compute weighted sum with domain calibration
        weighted_sum = 0.0
        total_weight = 0.0
        signal_breakdown = {}

        for signal_name, base_weight in self.BASE_WEIGHTS.items():
            value = signal_values.get(signal_name, 0.0)
            if signal_name in self.INVERTED_SIGNALS.get(self.domain, ()):
                value = 1.0 - value
            calibration_mult = self.calibration.get(signal_name, 1.0)
            adjusted_weight = base_weight * calibration_mult
            contribution = adjusted_weight * value

            weighted_sum += contribution
            total_weight += adjusted_weight
            signal_breakdown[signal_name] = round(contribution, 4)

        base_score = weighted_sum / max(total_weight, 1e-8)
        eq = min(base_score, 1.0)

        # Determine alert tier
        alert_tier = AlertTier.BACKGROUND
        for tier_name, threshold in self.ALERT_THRESHOLDS.items():
            if eq >= threshold:
                alert_tier = AlertTier(tier_name)
                break

        # Top contributing signals
        dominant_signals = sorted(
            signal_breakdown.keys(),
            key=lambda s: signal_breakdown[s],
            reverse=True
        )[:3]

        return EmergenceResult(
            emergence_quotient=round(eq, 3),
            alert_tier=alert_tier,
            domain=self.domain,
            base_score=round(base_score, 3),
            calibration_multiplier=round(
                sum(self.calibration.values()) / max(len(self.calibration), 1),
                3
            ),
            dominant_signals=dominant_signals,
            topology_type=signals.topology_type,
            signal_breakdown=signal_breakdown,
        )

    def __repr__(self) -> str:
        return f"UniversalEmergenceScorer(domain='{self.domain}')"
