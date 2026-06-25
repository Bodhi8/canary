"""
canary.detection
================
Physics-grounded anomaly detection for complex adaptive systems.

This module implements four detection mechanisms derived from the physics
of phase transitions in complex systems. Together they form the Physics
Signal Score (PSS) — the core of Canary's early warning capability.

Detection Mechanisms
--------------------
CriticalSlowingDownDetector
    Detects the signature of critical slowing down: rising AR(1)
    autocorrelation and rising variance preceding a phase transition.
    Based on: Scheffer et al., Nature 2009.

TransferEntropyDetector
    Measures directed information flow between actors. Detects dissipative
    structure formation: emergent networks maintained by concentrated
    internal information flow (rising internal/external TE ratio).
    Based on: Schreiber, Physical Review Letters 2000.

PowerLawDeviationDetector
    Monitors the power-law fit of event magnitude distributions. Tail
    excess (empirical > theoretical) signals anomalously large events
    preceding phase transition.
    Based on: Bak, Tang & Wiesenfeld, PRL 1987; Clauset et al., SIAM 2009.

MultiResolutionAnomalyDetector
    Runs statistical anomaly detection at 5 temporal resolutions
    simultaneously. Multi-resolution consensus is a renormalization-group
    signature of criticality — not statistical coincidence.

PhysicsSignalDetector
    Orchestrates all four detectors and returns the composite PSS.
"""

from canary.detection.critical_slowing_down import CriticalSlowingDownDetector
from canary.detection.transfer_entropy import TransferEntropyDetector
from canary.detection.power_law import PowerLawDeviationDetector
from canary.detection.multi_resolution import MultiResolutionAnomalyDetector
from canary.detection.physics_signal import PhysicsSignalDetector

__all__ = [
    "CriticalSlowingDownDetector",
    "TransferEntropyDetector",
    "PowerLawDeviationDetector",
    "MultiResolutionAnomalyDetector",
    "PhysicsSignalDetector",
]
