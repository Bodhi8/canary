"""
canary.detection.critical_slowing_down
=======================================
Detects critical slowing down (CSD) in time series signals.

Critical slowing down is the phenomenon where a system approaching a
critical transition loses its ability to recover from small perturbations.
The relaxation time τ diverges as: τ ~ |T - Tc|^(-ν)

This produces two observable signatures in time-series data that precede
the transition itself — sometimes by months to years:

1. Rising AR(1) autocorrelation: the system's current state becomes
   increasingly predictive of its future state as the restoring force
   weakens. AR(1) → 1 as the system approaches the critical point.

2. Rising variance: fluctuations grow in amplitude as the system loses
   its damping capacity.

Both trends are measured using Kendall's tau rank correlation on rolling
windows — a nonparametric test that makes no distributional assumptions.

References
----------
Scheffer, M. et al. (2009). Early-warning signals for critical transitions.
    Nature, 461, 53–59. https://doi.org/10.1038/nature08227

Dakos, V. et al. (2012). Methods for detecting early warnings of critical
    transitions in time series illustrated using simulated ecological data.
    PLOS ONE, 7(7), e41010.
"""

from __future__ import annotations

import numpy as np
from scipy import stats
from dataclasses import dataclass
from typing import Optional


@dataclass
class CSDResult:
    """Result of critical slowing down detection."""
    ar1_trend: float           # Kendall's tau for AR(1) trend
    ar1_current: float         # Most recent AR(1) value
    ar1_p_value: float         # p-value for AR(1) trend
    variance_trend: float      # Kendall's tau for variance trend
    variance_current: float    # Most recent variance value
    variance_p_value: float    # p-value for variance trend
    critical_slowing_down_detected: bool
    confidence: float          # composite confidence 0-1


class CriticalSlowingDownDetector:
    """
    Detects critical slowing down signatures in a univariate time series.

    Parameters
    ----------
    window_size : int
        Rolling window size for AR(1) and variance estimation. Default 20.
    ar1_tau_threshold : float
        Minimum Kendall's tau for AR(1) trend to flag CSD. Default 0.3.
    var_tau_threshold : float
        Minimum Kendall's tau for variance trend to flag CSD. Default 0.2.
    p_value_threshold : float
        Maximum p-value for trend significance. Default 0.05.

    Example
    -------
    >>> import numpy as np
    >>> detector = CriticalSlowingDownDetector(window_size=20)
    >>> # Simulate a signal approaching a critical transition
    >>> signal = np.cumsum(np.random.randn(200)) * np.linspace(1, 3, 200)
    >>> result = detector.detect(signal)
    >>> print(result.critical_slowing_down_detected)
    >>> print(f"AR(1) trend: {result.ar1_trend:.3f} (p={result.ar1_p_value:.4f})")
    """

    def __init__(
        self,
        window_size: int = 20,
        ar1_tau_threshold: float = 0.3,
        var_tau_threshold: float = 0.2,
        p_value_threshold: float = 0.05,
    ):
        self.window_size = window_size
        self.ar1_tau_threshold = ar1_tau_threshold
        self.var_tau_threshold = var_tau_threshold
        self.p_value_threshold = p_value_threshold

    def detect(self, timeseries: np.ndarray) -> CSDResult:
        """
        Detect critical slowing down in a univariate time series.

        Parameters
        ----------
        timeseries : np.ndarray
            1D array of signal values. Minimum length: 2 * window_size.

        Returns
        -------
        CSDResult
            Detection results including trend statistics and boolean flag.
        """
        if len(timeseries) < 2 * self.window_size:
            return CSDResult(
                ar1_trend=0.0, ar1_current=0.0, ar1_p_value=1.0,
                variance_trend=0.0, variance_current=0.0, variance_p_value=1.0,
                critical_slowing_down_detected=False, confidence=0.0
            )

        ar1_series = []
        variance_series = []

        for i in range(self.window_size, len(timeseries)):
            window = timeseries[i - self.window_size:i]

            # Detrend within window to remove slow drift
            x = np.arange(len(window), dtype=float)
            coeffs = np.polyfit(x, window, 1)
            detrended = window - np.polyval(coeffs, x)

            # AR(1): lag-1 autocorrelation of detrended window
            if np.std(detrended) > 0:
                ar1 = float(np.corrcoef(detrended[:-1], detrended[1:])[0, 1])
            else:
                ar1 = 0.0

            ar1_series.append(ar1)
            variance_series.append(float(np.var(detrended)))

        ar1_arr = np.array(ar1_series)
        var_arr = np.array(variance_series)
        time_idx = np.arange(len(ar1_arr))

        # Kendall's tau: monotonic trend test (nonparametric)
        ar1_tau, ar1_p = stats.kendalltau(time_idx, ar1_arr)
        var_tau, var_p = stats.kendalltau(time_idx, var_arr)

        csd_detected = (
            ar1_tau > self.ar1_tau_threshold and ar1_p < self.p_value_threshold and
            var_tau > self.var_tau_threshold and var_p < self.p_value_threshold
        )

        # Composite confidence: geometric mean of normalized tau values
        ar1_conf = min(max(ar1_tau / self.ar1_tau_threshold, 0.0), 1.0)
        var_conf = min(max(var_tau / self.var_tau_threshold, 0.0), 1.0)
        confidence = float(np.sqrt(ar1_conf * var_conf)) if csd_detected else 0.0

        return CSDResult(
            ar1_trend=float(ar1_tau),
            ar1_current=float(ar1_arr[-1]),
            ar1_p_value=float(ar1_p),
            variance_trend=float(var_tau),
            variance_current=float(var_arr[-1]),
            variance_p_value=float(var_p),
            critical_slowing_down_detected=bool(csd_detected),
            confidence=confidence,
        )
