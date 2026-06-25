"""
canary.detection.physics_signal
================================
Orchestrates all four physics-derived detectors into a composite
Physics Signal Score (PSS).

Each component maps to a specific physical emergence mechanism:
- CSD:            system approaching critical threshold
- Transfer entropy: dissipative structure forming
- Power law:      system generating anomalously large events
- Multi-resolution: scale invariance (renormalization signature)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import Optional

from canary.detection.critical_slowing_down import CriticalSlowingDownDetector
from canary.detection.transfer_entropy import TransferEntropyDetector
from canary.detection.power_law import PowerLawDeviationDetector
from canary.detection.multi_resolution import MultiResolutionAnomalyDetector


@dataclass
class PhysicsSignalScore:
    """Composite physics signal score for a monitored cluster."""
    physics_signal_score: float        # composite 0-1
    csd_component: float
    transfer_entropy_component: float
    power_law_component: float
    multi_resolution_component: float
    dominant_mechanism: str
    csd_detected: bool
    dissipative_structure_forming: bool
    phase_transition_signal: bool
    emergence_candidate: bool


class PhysicsSignalDetector:
    """
    Orchestrates all four physics-derived detectors.

    Parameters
    ----------
    csd_window : int
        Rolling window for CSD detection. Default 20.
    te_ie_threshold : float
        Internal/external TE ratio threshold. Default 2.0.
    pl_tail_threshold : float
        Power law tail excess threshold. Default 1.5.
    mr_resolution_threshold : int
        Resolutions required for emergence_candidate. Default 3.

    Example
    -------
    >>> import numpy as np, pandas as pd
    >>> detector = PhysicsSignalDetector()
    >>>
    >>> signal = pd.Series(
    ...     np.cumsum(np.random.randn(200)),
    ...     index=pd.date_range('2023-01-01', periods=200, freq='W')
    ... )
    >>> actor_signals = {
    ...     'actor_a': np.random.randn(100),
    ...     'actor_b': np.random.randn(100),
    ... }
    >>> result = detector.compute(
    ...     timeseries=signal,
    ...     actor_signals=actor_signals,
    ...     event_magnitudes=np.abs(np.random.randn(200)) * 10,
    ... )
    >>> print(f"PSS: {result.physics_signal_score:.3f}")
    >>> print(f"Dominant mechanism: {result.dominant_mechanism}")
    """

    def __init__(
        self,
        csd_window: int = 20,
        te_ie_threshold: float = 2.0,
        pl_tail_threshold: float = 1.5,
        mr_resolution_threshold: int = 3,
    ):
        self.csd_detector = CriticalSlowingDownDetector(window_size=csd_window)
        self.te_detector = TransferEntropyDetector(ie_ratio_threshold=te_ie_threshold)
        self.pl_detector = PowerLawDeviationDetector(
            tail_excess_threshold=pl_tail_threshold
        )
        self.mr_detector = MultiResolutionAnomalyDetector(
            emergence_resolution_threshold=mr_resolution_threshold
        )

    def compute(
        self,
        timeseries: Optional[pd.Series] = None,
        actor_signals: Optional[dict[str, np.ndarray]] = None,
        event_magnitudes: Optional[np.ndarray] = None,
        community_members: Optional[list[str]] = None,
    ) -> PhysicsSignalScore:
        """
        Compute the Physics Signal Score for a cluster.

        At least one of timeseries, actor_signals, or event_magnitudes
        must be provided. Pass all three for the strongest signal coverage.
        """

        # 1. Critical Slowing Down
        csd_score = 0.0
        csd_detected = False
        if timeseries is not None:
            csd_result = self.csd_detector.detect(timeseries.values)
            csd_detected = csd_result.critical_slowing_down_detected
            if csd_detected:
                csd_score = min(
                    0.5 * min(abs(csd_result.ar1_trend) / 0.5, 1.0) +
                    0.5 * min(abs(csd_result.variance_trend) / 0.5, 1.0),
                    1.0
                )

        # 2. Transfer Entropy
        te_score = 0.0
        dissipative = False
        if actor_signals and len(actor_signals) >= 2:
            te_result = self.te_detector.detect(
                actor_signals, community_members=community_members
            )
            dissipative = te_result.dissipative_structure_forming
            ie_ratio = te_result.internal_external_ratio
            te_score = min((ie_ratio - 1.0) / 3.0, 1.0) if ie_ratio > 1.0 else 0.0

        # 3. Power Law Deviation
        pl_score = 0.0
        phase_signal = False
        if event_magnitudes is not None and len(event_magnitudes) >= 50:
            pl_result = self.pl_detector.detect(event_magnitudes)
            phase_signal = pl_result.phase_transition_signal
            tail_excess = pl_result.tail_excess_ratio
            pl_score = min((tail_excess - 1.0) / 2.0, 1.0) if tail_excess > 1.0 else 0.0

        # 4. Multi-Resolution
        mr_score = 0.0
        emergence_candidate = False
        if timeseries is not None:
            mr_result = self.mr_detector.detect(timeseries)
            emergence_candidate = mr_result.emergence_candidate
            mr_score = mr_result.multi_resolution_score

        # Composite PSS
        pss = (
            0.30 * csd_score +
            0.25 * te_score +
            0.20 * pl_score +
            0.25 * mr_score
        )

        # Dominant mechanism
        mechanisms = [
            ("critical_slowing_down", csd_score),
            ("dissipative_structure", te_score),
            ("criticality_power_law", pl_score),
            ("scale_invariance", mr_score),
        ]
        dominant = max(mechanisms, key=lambda x: x[1])[0]

        return PhysicsSignalScore(
            physics_signal_score=round(pss, 3),
            csd_component=round(csd_score, 3),
            transfer_entropy_component=round(te_score, 3),
            power_law_component=round(pl_score, 3),
            multi_resolution_component=round(mr_score, 3),
            dominant_mechanism=dominant,
            csd_detected=csd_detected,
            dissipative_structure_forming=dissipative,
            phase_transition_signal=phase_signal,
            emergence_candidate=emergence_candidate,
        )
