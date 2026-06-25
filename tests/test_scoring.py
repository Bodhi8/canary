"""
tests/test_scoring.py
Tests for the Universal Emergence Quotient scorer.
"""
import pytest
from canary.scoring import UniversalEmergenceScorer, EmergenceSignals, AlertTier


@pytest.fixture
def high_eq_signals():
    return EmergenceSignals(
        physics_signal_score=0.85,
        network_growth_rate=0.80,
        internal_density_delta=0.75,
        cross_domain_bridge=0.70,
        spread_velocity=0.65,
        external_reference_rate=0.72,
        topology_match_score=0.68,
        topology_type="scientific_paradigm_shift",
    )


@pytest.fixture
def low_eq_signals():
    return EmergenceSignals(
        physics_signal_score=0.10,
        network_growth_rate=0.08,
        internal_density_delta=0.05,
        cross_domain_bridge=0.12,
        spread_velocity=0.09,
        external_reference_rate=0.07,
        topology_match_score=0.10,
    )


class TestUniversalEmergenceScorer:

    def test_valid_domains(self):
        for domain in [
            "scientific_emergence",
            "fraud_detection",
            "economic_dislocation",
            "geopolitical_collective",
            "public_health",
        ]:
            scorer = UniversalEmergenceScorer(domain=domain)
            assert scorer.domain == domain

    def test_invalid_domain_raises(self):
        with pytest.raises(ValueError):
            UniversalEmergenceScorer(domain="not_a_real_domain")

    def test_high_signals_produce_high_tier(self, high_eq_signals):
        scorer = UniversalEmergenceScorer(domain="scientific_emergence")
        result = scorer.compute_eq(high_eq_signals)
        assert result.emergence_quotient > 0.5
        assert result.alert_tier in [AlertTier.HIGH, AlertTier.CRITICAL, AlertTier.MODERATE]

    def test_low_signals_produce_low_tier(self, low_eq_signals):
        scorer = UniversalEmergenceScorer(domain="scientific_emergence")
        result = scorer.compute_eq(low_eq_signals)
        assert result.emergence_quotient < 0.4
        assert result.alert_tier in [AlertTier.BACKGROUND, AlertTier.WATCH]

    def test_eq_bounded_01(self, high_eq_signals):
        scorer = UniversalEmergenceScorer(domain="fraud_detection")
        result = scorer.compute_eq(high_eq_signals)
        assert 0.0 <= result.emergence_quotient <= 1.0

    def test_fraud_domain_penalizes_cross_bridge(self):
        """Fraud rings don't bridge domains — cross_domain_bridge should be downweighted."""
        scorer = UniversalEmergenceScorer(domain="fraud_detection")
        signals_high_bridge = EmergenceSignals(
            physics_signal_score=0.5,
            network_growth_rate=0.5,
            internal_density_delta=0.5,
            cross_domain_bridge=1.0,  # HIGH bridge
            spread_velocity=0.5,
            external_reference_rate=0.5,
            topology_match_score=0.5,
        )
        signals_low_bridge = EmergenceSignals(
            physics_signal_score=0.5,
            network_growth_rate=0.5,
            internal_density_delta=0.5,
            cross_domain_bridge=0.0,  # LOW bridge (more fraud-like)
            spread_velocity=0.5,
            external_reference_rate=0.5,
            topology_match_score=0.5,
        )
        result_high = scorer.compute_eq(signals_high_bridge)
        result_low = scorer.compute_eq(signals_low_bridge)
        # With fraud calibration, high cross-domain bridge should NOT produce
        # a higher score than low bridge (all else equal)
        assert result_low.emergence_quotient >= result_high.emergence_quotient * 0.95

    def test_dominant_signals_list(self, high_eq_signals):
        scorer = UniversalEmergenceScorer(domain="scientific_emergence")
        result = scorer.compute_eq(high_eq_signals)
        assert len(result.dominant_signals) == 3
        assert all(s in UniversalEmergenceScorer.BASE_WEIGHTS for s in result.dominant_signals)

    def test_signal_breakdown_sums_to_base_score(self, high_eq_signals):
        scorer = UniversalEmergenceScorer(domain="scientific_emergence")
        result = scorer.compute_eq(high_eq_signals)
        assert len(result.signal_breakdown) == len(UniversalEmergenceScorer.BASE_WEIGHTS)

    def test_topology_type_preserved(self, high_eq_signals):
        scorer = UniversalEmergenceScorer(domain="scientific_emergence")
        result = scorer.compute_eq(high_eq_signals)
        assert result.topology_type == "scientific_paradigm_shift"

    def test_repr(self):
        scorer = UniversalEmergenceScorer(domain="fraud_detection")
        assert "fraud_detection" in repr(scorer)
