"""Canary quickstart: physics signals and an emergence score on synthetic data.

Runs offline in a few seconds. A weekly activity series drifts toward a tipping point
(slower recovery, rising variance, then a level shift), and its event sizes grow a
heavier tail than a clean power law. Canary scores the series, then turns the physics
score into an Emergence Quotient for the fraud-detection domain.
"""

import numpy as np
import pandas as pd

from canary.detection import PhysicsSignalDetector
from canary.scoring import EmergenceSignals, UniversalEmergenceScorer

rng = np.random.default_rng(7)

# Hourly activity for 30 days: AR(1) noise whose memory rises toward the end,
# then a level shift over the last four days.
n = 24 * 30
phi = np.linspace(0.2, 0.95, n)
x = np.zeros(n)
for t in range(1, n):
    x[t] = phi[t] * x[t - 1] + rng.normal()
x[-96:] += 6.0
series = pd.Series(x, index=pd.date_range("2026-01-01", periods=n, freq="1h"))

# Event sizes: a clean power law plus a cluster of outsized events.
events = (rng.pareto(2.5, 500) + 1) * 10
events[-25:] *= 8

physics = PhysicsSignalDetector().compute(timeseries=series, event_magnitudes=events)
print(f"Physics signal score: {physics.physics_signal_score:.3f}")
print(f"  dominant mechanism: {physics.dominant_mechanism}")
print(f"  critical slowing down: {physics.csd_detected}")
print(f"  heavy-tail phase signal: {physics.phase_transition_signal}")

signals = EmergenceSignals(
    physics_signal_score=physics.physics_signal_score,
    network_growth_rate=0.6,
    internal_density_delta=0.7,
    cross_domain_bridge=0.1,  # a ring that keeps to itself
    spread_velocity=0.4,
    external_reference_rate=0.3,
    topology_match_score=0.6,
)
result = UniversalEmergenceScorer(domain="fraud_detection").compute_eq(signals)
print(f"Emergence Quotient: {result.emergence_quotient:.3f} [{result.alert_tier.value}]")
print(f"  top signals: {', '.join(result.dominant_signals)}")
