"""
canary.detection.power_law
===========================
Power law fit and tail deviation detection.

Complex systems near criticality produce power-law distributed event
sizes: P(x) ~ x^(-α). A 'bump' in the tail — empirical tail exceeding
the theoretical power-law prediction — signals the system is generating
anomalously large events, a precursor to phase transition.

References
----------
Bak, P., Tang, C., & Wiesenfeld, K. (1987). Self-organized criticality.
    Physical Review Letters, 59(4), 381–384.

Clauset, A., Shalizi, C. R., & Newman, M. E. J. (2009). Power-law
    distributions in empirical data. SIAM Review, 51(4), 661–703.
"""

from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from loguru import logger


@dataclass
class PowerLawResult:
    alpha: float                  # power law exponent
    xmin: float                   # minimum value where PL holds
    tail_excess_ratio: float      # empirical / theoretical tail probability
    phase_transition_signal: bool
    n_samples: int
    fit_quality: str              # 'good' | 'marginal' | 'poor' | 'insufficient'


class PowerLawDeviationDetector:
    """
    Fits a power law to event magnitude distribution and detects tail excess.

    Parameters
    ----------
    tail_percentile : float
        Percentile above which to measure tail. Default 95.
    tail_excess_threshold : float
        Ratio above which tail excess flags phase transition signal. Default 1.5.
    min_samples : int
        Minimum samples required for fitting. Default 50.
    """

    def __init__(
        self,
        tail_percentile: float = 95.0,
        tail_excess_threshold: float = 1.5,
        min_samples: int = 50,
    ):
        self.tail_percentile = tail_percentile
        self.tail_excess_threshold = tail_excess_threshold
        self.min_samples = min_samples

    def detect(self, values: np.ndarray) -> PowerLawResult:
        """
        Fit power law and compute tail excess ratio.

        Parameters
        ----------
        values : np.ndarray
            1D array of event magnitudes (positive values).
        """
        values = np.array(values, dtype=float)
        values = values[values > 0]

        if len(values) < self.min_samples:
            return PowerLawResult(
                alpha=0.0, xmin=0.0, tail_excess_ratio=1.0,
                phase_transition_signal=False,
                n_samples=len(values), fit_quality='insufficient'
            )

        try:
            import powerlaw as pl_lib
            fit = pl_lib.Fit(values, discrete=False, verbose=False)
            alpha = float(fit.alpha)
            xmin = float(fit.xmin)

            # Theoretical tail probability under fitted power law
            threshold = np.percentile(values, self.tail_percentile)
            # powerlaw's ccdf is conditional on x >= xmin; scale it by the share
            # of values in the fitted tail to compare with the empirical tail.
            # Below xmin the fitted law says nothing, so there is no excess.
            empirical_tail = float(np.mean(values > threshold))
            if threshold >= xmin:
                share_in_tail = float(np.mean(values >= xmin))
                theoretical_tail = share_in_tail * float(
                    fit.power_law.ccdf(np.array([threshold]))[0]
                )
            else:
                theoretical_tail = empirical_tail

            tail_excess = empirical_tail / max(theoretical_tail, 1e-6)
            fit_quality = 'good' if fit.sigma < 0.3 else 'marginal'

        except ImportError:
            # Fallback: manual MLE estimate for power law exponent
            xmin = float(np.percentile(values, 10))
            tail_vals = values[values >= xmin]
            if len(tail_vals) < 2:
                return PowerLawResult(0.0, 0.0, 1.0, False, len(values), 'poor')
            alpha = float(1 + len(tail_vals) / np.sum(np.log(tail_vals / xmin)))
            threshold = np.percentile(values, self.tail_percentile)
            empirical_tail = float(np.mean(values > threshold))
            theoretical_tail = float((threshold / xmin) ** (1 - alpha)
                                      if alpha > 1 else 0.01)
            tail_excess = empirical_tail / max(theoretical_tail, 1e-6)
            fit_quality = 'marginal'
        except Exception as e:
            logger.warning(f"[power_law] Fit failed: {e}")
            return PowerLawResult(0.0, 0.0, 1.0, False, len(values), 'poor')

        return PowerLawResult(
            alpha=alpha,
            xmin=xmin,
            tail_excess_ratio=float(tail_excess),
            phase_transition_signal=tail_excess > self.tail_excess_threshold,
            n_samples=len(values),
            fit_quality=fit_quality,
        )
