"""
canary.detection.multi_resolution
===================================
Multi-resolution statistical anomaly detection.

Runs ensemble anomaly detection at 5 temporal resolutions simultaneously:
1H, 1D, 7D, 30D, 90D. Anomaly at multiple resolutions = scale invariance,
a renormalization-group signature of criticality.

Ensemble of three methods per resolution:
- Rolling z-score (statistical baseline deviation)
- PELT change point detection (structural break)
- Isolation Forest (multivariate anomaly)

Consensus: anomaly flagged if 2+ methods agree on recent periods.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class MultiResolutionResult:
    resolution_results: dict[str, dict]
    multi_resolution_score: float       # fraction of resolutions with anomaly
    emergence_candidate: bool           # True if 3+ resolutions flag anomaly
    anomalous_resolutions: list[str]


class MultiResolutionAnomalyDetector:
    """
    Runs ensemble anomaly detection at multiple temporal resolutions.

    Parameters
    ----------
    resolutions : list[str]
        Pandas offset strings for resampling. Default: 5 resolutions.
    consensus_threshold : int
        Number of methods that must agree to flag anomaly. Default 2.
    emergence_resolution_threshold : int
        Number of resolutions that must flag anomaly for emergence_candidate.
        Default 3.

    Example
    -------
    >>> import numpy as np, pandas as pd
    >>> detector = MultiResolutionAnomalyDetector()
    >>> dates = pd.date_range('2023-01-01', periods=500, freq='1h')
    >>> values = np.random.randn(500)
    >>> values[-50:] += 3.0  # inject anomaly
    >>> series = pd.Series(values, index=dates)
    >>> result = detector.detect(series)
    >>> print(f"Emergence candidate: {result.emergence_candidate}")
    >>> print(f"Score: {result.multi_resolution_score:.2f}")
    """

    RESOLUTIONS = ["1h", "1D", "7D", "30D", "90D"]

    def __init__(
        self,
        resolutions: list[str] | None = None,
        consensus_threshold: int = 2,
        emergence_resolution_threshold: int = 3,
    ):
        self.resolutions = resolutions or self.RESOLUTIONS
        self.consensus_threshold = consensus_threshold
        self.emergence_threshold = emergence_resolution_threshold

    def detect(
        self,
        timeseries: pd.Series,
        entity_id: str = "",
    ) -> MultiResolutionResult:
        """
        Run multi-resolution anomaly detection.

        Parameters
        ----------
        timeseries : pd.Series
            Time-indexed series of signal values.
        entity_id : str
            Optional identifier for logging.
        """
        results = {}
        anomalous_resolutions = []

        for resolution in self.resolutions:
            try:
                resampled = timeseries.resample(resolution).mean().dropna()
                if len(resampled) < 10:
                    results[resolution] = {"anomaly_detected": False,
                                            "reason": "insufficient_data"}
                    continue

                anomaly = self._detect_at_resolution(resampled)
                results[resolution] = anomaly

                if anomaly["anomaly_detected"]:
                    anomalous_resolutions.append(resolution)

            except Exception as e:
                logger.debug(f"[multi_res] Resolution {resolution} failed: {e}")
                results[resolution] = {"anomaly_detected": False, "error": str(e)}

        score = len(anomalous_resolutions) / len(self.resolutions)

        return MultiResolutionResult(
            resolution_results=results,
            multi_resolution_score=score,
            emergence_candidate=len(anomalous_resolutions) >= self.emergence_threshold,
            anomalous_resolutions=anomalous_resolutions,
        )

    def _detect_at_resolution(self, series: pd.Series) -> dict:
        """Run ensemble detection at a single resolution."""
        values = series.values
        n = len(values)
        recent_n = min(4, n // 4)

        # Method 1: z-score of the recent points against a baseline window that
        # ends just before them, so a sustained shift cannot hide inside its own
        # baseline.
        window = min(12, n // 3)
        baseline = values[-(recent_n + window):-recent_n]
        base_std = float(np.std(baseline, ddof=1)) if len(baseline) > 1 else 0.0
        recent_z = (
            (values[-recent_n:] - float(np.mean(baseline))) / base_std
            if base_std > 0 else np.zeros(recent_n)
        )
        z_max = float(np.abs(recent_z).max())
        stat_anomaly = bool(z_max > 3.0)

        # Method 2: Change point detection (PELT)
        recent_breakpoint = False
        try:
            import ruptures as rpt
            # Mean-shift change points with a BIC-style penalty from a robust
            # noise estimate. jump=1 lets a change land on any index (the
            # ruptures default of 5 snaps it to multiples of 5).
            sigma = np.median(np.abs(np.diff(values))) / (0.6745 * np.sqrt(2))
            pen = max(2.0 * sigma**2 * np.log(n), 1e-8)
            algo = rpt.Pelt(model="l2", min_size=2, jump=1).fit(values)
            # ruptures always ends the list with n; the real change points
            # are the ones before it.
            changes = [b for b in algo.predict(pen=pen) if b < n]
            if changes:
                recent_breakpoint = (n - changes[-1]) < recent_n + 1
        except ImportError:
            # Fallback: simple variance change detection
            if n >= 20:
                var_first = np.var(values[:n//2])
                var_last = np.var(values[n//2:])
                recent_breakpoint = var_last > 2.5 * var_first
        except Exception:
            pass

        # Method 3: Isolation Forest
        iso_anomaly = False
        try:
            from sklearn.ensemble import IsolationForest
            features = np.column_stack([
                values,
                np.gradient(values),
                np.convolve(values, np.ones(3)/3, mode='same')
            ])
            iso = IsolationForest(contamination=0.05, random_state=42)
            preds = iso.fit_predict(features)
            iso_anomaly = bool(np.sum(preds[-recent_n:] == -1) >= recent_n // 2)
        except Exception:
            pass

        # Consensus
        method_votes = sum([stat_anomaly, recent_breakpoint, iso_anomaly])
        consensus = method_votes >= self.consensus_threshold

        return {
            "anomaly_detected": bool(consensus),
            "method_votes": int(method_votes),
            "z_score_max_recent": z_max,
            "change_point_recent": recent_breakpoint,
            "isolation_anomaly": iso_anomaly,
        }
