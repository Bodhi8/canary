"""
canary.interface.alert_formatter
==================================
Formats EmergenceResult objects as human-readable alert cards.

The alert card format is designed to be actionable at a glance:
domain, EQ score, tier, dominant signals, and recommended actions.
"""
from __future__ import annotations
from typing import Optional


class AlertFormatter:
    """
    Formats an EmergenceResult as a readable terminal alert card.

    Example
    -------
    >>> from canary.interface import AlertFormatter
    >>> formatter = AlertFormatter()
    >>> card = formatter.format(result, cluster_metadata={'top_terms': ['fraud', 'billing']})
    >>> print(card)
    """

    def format(
        self,
        result,
        cluster_metadata: Optional[dict] = None,
    ) -> str:
        meta = cluster_metadata or {}
        width = 64

        lines = [
            f"CANARY ALERT — TIER {result.alert_tier.value}",
            "━" * width,
            f"{'Domain:':<22} {result.domain}",
            f"{'Emergence Quotient:':<22} {result.emergence_quotient:.3f}",
            f"{'Alert Tier:':<22} {result.alert_tier.value}",
        ]

        if meta.get("top_terms"):
            lines.append(f"{'Top Terms:':<22} {', '.join(meta['top_terms'][:5])}")

        if meta.get("cluster_size"):
            lines.append(f"{'Cluster Size:':<22} {meta['cluster_size']}")

        if meta.get("first_detected"):
            lines.append(f"{'First Detected:':<22} {meta['first_detected']}")

        if result.topology_type:
            lines.append(f"{'Topology Match:':<22} {result.topology_type}")

        lines.append("")
        lines.append("SIGNAL BREAKDOWN")

        for sig, val in sorted(
            result.signal_breakdown.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            strength = "▲ STRONG" if val > 0.08 else "● MOD" if val > 0.04 else "▽ LOW"
            lines.append(f"  {sig:<32} {val:.3f}  {strength}")

        lines.append("")
        if result.alert_tier.value in ("CRITICAL", "HIGH"):
            lines.append("RECOMMENDED ACTIONS")
            lines.append(f"  → Expert review required ({result.alert_tier.value} tier)")
            lines.append(f"  → Domain: {result.domain}")
            if result.topology_type:
                lines.append(f"  → Pattern matches: {result.topology_type}")

        return "\n".join(lines)
