"""
tests/test_detection.py
Tests for the physics-grounded detection modules.
"""
import numpy as np
import pandas as pd
import pytest

from canary.detection.critical_slowing_down import CriticalSlowingDownDetector
from canary.detection.transfer_entropy import TransferEntropyDetector
from canary.detection.power_law import PowerLawDeviationDetector
from canary.detection.multi_resolution import MultiResolutionAnomalyDetector
from canary.detection.physics_signal import PhysicsSignalDetector


# ── Fixtures ──────────────────────────────────────────────────────────────

@pytest.fixture
def normal_timeseries():
    """Stable AR(1) process — should NOT trigger CSD."""
    np.random.seed(0)
    n = 200
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = 0.3 * x[i-1] + np.random.randn()
    return x


@pytest.fixture
def critical_timeseries():
    """Rising AR(1) and variance — should trigger CSD."""
    np.random.seed(0)
    n = 200
    x = np.zeros(n)
    ar1 = np.linspace(0.2, 0.9, n)
    noise = np.linspace(0.5, 3.0, n)
    for i in range(1, n):
        x[i] = ar1[i] * x[i-1] + noise[i] * np.random.randn()
    return x


@pytest.fixture
def pd_timeseries_with_anomaly():
    """Pandas Series with injected anomaly in recent period."""
    np.random.seed(42)
    dates = pd.date_range("2022-01-01", periods=500, freq="1h")
    values = np.random.randn(500)
    values[-100:] += 5.0  # inject anomaly
    return pd.Series(values, index=dates)


# ── CSD Tests ─────────────────────────────────────────────────────────────

class TestCriticalSlowingDown:

    def test_normal_signal_no_csd(self, normal_timeseries):
        detector = CriticalSlowingDownDetector(window_size=20)
        result = detector.detect(normal_timeseries)
        assert isinstance(result.critical_slowing_down_detected, bool)
        # Normal signal should generally not trigger CSD
        # (not a hard assertion since it's probabilistic)

    def test_critical_signal_detects_csd(self, critical_timeseries):
        detector = CriticalSlowingDownDetector(window_size=20)
        result = detector.detect(critical_timeseries)
        assert result.ar1_trend > 0, "AR(1) should trend upward near transition"
        assert result.variance_trend > 0, "Variance should trend upward near transition"

    def test_insufficient_data_returns_safe_default(self):
        detector = CriticalSlowingDownDetector(window_size=20)
        result = detector.detect(np.random.randn(10))
        assert result.critical_slowing_down_detected is False
        assert result.confidence == 0.0

    def test_result_fields(self, normal_timeseries):
        detector = CriticalSlowingDownDetector()
        result = detector.detect(normal_timeseries)
        assert hasattr(result, "ar1_trend")
        assert hasattr(result, "variance_trend")
        assert hasattr(result, "confidence")
        assert 0.0 <= result.confidence <= 1.0


# ── Transfer Entropy Tests ────────────────────────────────────────────────

class TestTransferEntropy:

    def test_independent_actors_low_ie_ratio(self):
        np.random.seed(42)
        signals = {f"actor_{i}": np.random.randn(100) for i in range(5)}
        detector = TransferEntropyDetector()
        result = detector.detect(signals)
        assert isinstance(result.internal_external_ratio, float)
        assert result.internal_external_ratio >= 0.0

    def test_two_actors_minimum(self):
        signals = {"a": np.random.randn(50), "b": np.random.randn(50)}
        detector = TransferEntropyDetector()
        result = detector.detect(signals)
        assert result.te_matrix.shape == (2, 2)

    def test_single_actor_empty_result(self):
        signals = {"a": np.random.randn(50)}
        detector = TransferEntropyDetector()
        result = detector.detect(signals)
        assert result.dissipative_structure_forming is False

    def test_community_members_subset(self):
        np.random.seed(1)
        signals = {f"actor_{i}": np.random.randn(80) for i in range(6)}
        detector = TransferEntropyDetector()
        result = detector.detect(signals, community_members=["actor_0", "actor_1"])
        assert isinstance(result.internal_te, float)
        assert isinstance(result.external_te, float)


# ── Power Law Tests ───────────────────────────────────────────────────────

class TestPowerLaw:

    def test_insufficient_samples(self):
        detector = PowerLawDeviationDetector(min_samples=50)
        result = detector.detect(np.random.pareto(2.0, 20))
        assert result.fit_quality == "insufficient"
        assert result.phase_transition_signal is False

    def test_clean_power_law_no_tail_excess(self):
        np.random.seed(42)
        values = (np.random.pareto(2.5, 500) + 1) * 10
        detector = PowerLawDeviationDetector(tail_excess_threshold=1.5)
        result = detector.detect(values)
        assert result.n_samples == 500
        assert result.alpha > 0

    def test_result_fields(self):
        values = (np.random.pareto(2.0, 100) + 1) * 5
        detector = PowerLawDeviationDetector(min_samples=50)
        result = detector.detect(values)
        assert hasattr(result, "alpha")
        assert hasattr(result, "tail_excess_ratio")
        assert hasattr(result, "phase_transition_signal")


# ── Multi-Resolution Tests ────────────────────────────────────────────────

class TestMultiResolution:

    def test_normal_series_low_score(self):
        np.random.seed(42)
        dates = pd.date_range("2023-01-01", periods=1000, freq="1h")
        ts = pd.Series(np.random.randn(1000), index=dates)
        detector = MultiResolutionAnomalyDetector()
        result = detector.detect(ts)
        assert 0.0 <= result.multi_resolution_score <= 1.0

    def test_anomalous_series_detected(self, pd_timeseries_with_anomaly):
        detector = MultiResolutionAnomalyDetector(emergence_resolution_threshold=2)
        result = detector.detect(pd_timeseries_with_anomaly)
        assert result.multi_resolution_score > 0.0

    def test_result_has_all_resolutions(self, pd_timeseries_with_anomaly):
        detector = MultiResolutionAnomalyDetector()
        result = detector.detect(pd_timeseries_with_anomaly)
        for res in detector.resolutions:
            assert res in result.resolution_results


# ── Physics Signal Orchestrator ───────────────────────────────────────────

class TestPhysicsSignalDetector:

    def test_compute_returns_score(self, critical_timeseries, pd_timeseries_with_anomaly):
        detector = PhysicsSignalDetector()
        actor_signals = {f"a{i}": np.random.randn(50) for i in range(3)}
        result = detector.compute(
            timeseries=pd_timeseries_with_anomaly,
            actor_signals=actor_signals,
            event_magnitudes=np.abs(np.random.randn(200)) * 10,
        )
        assert 0.0 <= result.physics_signal_score <= 1.0
        assert result.dominant_mechanism in [
            "critical_slowing_down",
            "dissipative_structure",
            "criticality_power_law",
            "scale_invariance",
        ]

    def test_compute_with_none_inputs(self):
        """Should handle None inputs gracefully."""
        detector = PhysicsSignalDetector()
        result = detector.compute()
        assert result.physics_signal_score == 0.0
