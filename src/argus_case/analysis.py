"""Select one defensible finding about Enron's 2001 internal network."""

from __future__ import annotations

from pathlib import Path
import json

import pandas as pd

from .events import EVENT_DATE, SPLIT_DATE, clean_weekly
from .network import METRICS, PeriodComparison, compare_periods


LABELS = {
    "messages": "internal message volume",
    "active_nodes": "active internal participants",
    "edges": "distinct internal communication ties",
    "density": "internal network density",
    "avg_degree": "average internal degree",
    "largest_component_share": "share of people in the largest connected component",
    "degree_centralization": "degree centralisation",
    "avg_clustering": "average local clustering",
    "transitivity": "global clustering (transitivity)",
    "degree_assortativity": "degree assortativity",
    "max_k_core": "maximum k-core",
    "degree_gini": "degree inequality (Gini)",
    "reciprocity": "reciprocity of internal ties",
}


def _confidence(c: PeriodComparison) -> str:
    excludes_zero = c.ci_low > 0 or c.ci_high < 0
    if c.p_value < 0.01 and excludes_zero:
        return "high"
    if c.p_value < 0.05 and excludes_zero:
        return "moderate"
    return "exploratory"


def _direction(c: PeriodComparison) -> str:
    if c.metric == "degree_centralization":
        return "became more centralised" if c.difference > 0 else "became less centralised"
    if c.metric == "largest_component_share":
        return "became more concentrated" if c.difference > 0 else "became less concentrated"
    if c.metric == "degree_assortativity":
        return "became more assortative" if c.difference > 0 else "became less assortative"
    if c.metric == "degree_gini":
        return "became more unequal" if c.difference > 0 else "became more equal"
    return "rose" if c.difference > 0 else "fell"


def select_primary(comparisons: list[PeriodComparison]) -> PeriodComparison:
    significant = [c for c in comparisons if c.p_value < 0.05 and (c.ci_low > 0 or c.ci_high < 0)]
    pool = significant or comparisons
    return max(pool, key=lambda c: abs(c.percent_change) if pd.notna(c.percent_change) else 0.0)


def robustness(weekly: pd.DataFrame, primary_metric: str) -> list[dict[str, object]]:
    out = []
    base_direction: bool | None = None
    for split in ["2001-06-01", SPLIT_DATE, "2001-10-01"]:
        comps = compare_periods(weekly, split=split)
        c = next((x for x in comps if x.metric == primary_metric), None)
        if c is None:
            continue
        if base_direction is None:
            base_direction = c.difference > 0
        out.append(
            {
                "split": split,
                "difference": c.difference,
                "percent_change": c.percent_change,
                "p_value": c.p_value,
                "ci_low": c.ci_low,
                "ci_high": c.ci_high,
                "same_direction": (c.difference > 0) == base_direction,
            }
        )
    return out


def build_finding(weekly: pd.DataFrame, monthly: pd.DataFrame, out: str | Path) -> dict[str, object]:
    weekly = clean_weekly(weekly)
    comparisons = compare_periods(weekly, split=SPLIT_DATE)
    if not comparisons:
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        payload = {
            "split": SPLIT_DATE,
            "primary": None,
            "reason": "insufficient weekly data for a pre/post comparison",
            "comparisons": [],
            "robustness": [],
            "monthly": monthly.to_dict(orient="records"),
        }
        (out / "finding.json").write_text(json.dumps(payload, indent=2))
        (out / "finding.md").write_text("# Finding\n\nInsufficient weekly data for a pre/post comparison.\n")
        pd.DataFrame().to_csv(out / "comparisons.csv", index=False)
        return payload
    primary = select_primary(comparisons)
    robustness_rows = robustness(weekly, primary.metric)
    label = LABELS[primary.metric]
    direction = _direction(primary)
    confidence = _confidence(primary)
    comparisons_payload = [
        {
            "metric": c.metric,
            "label": LABELS[c.metric],
            "early_mean": c.early_mean,
            "late_mean": c.late_mean,
            "difference": c.difference,
            "percent_change": c.percent_change,
            "p_value": c.p_value,
            "ci_low": c.ci_low,
            "ci_high": c.ci_high,
            "early_weeks": c.early_n,
            "late_weeks": c.late_n,
        }
        for c in comparisons
    ]
    payload = {
        "split": SPLIT_DATE,
        "event": f"Jeff Skilling resigned as CEO and Kenneth Lay returned on {EVENT_DATE}; the event week is excluded and the first full post-event week starts {SPLIT_DATE}",
        "primary": {
            "metric": primary.metric,
            "label": label,
            "early_mean": primary.early_mean,
            "late_mean": primary.late_mean,
            "difference": primary.difference,
            "percent_change": primary.percent_change,
            "p_value": primary.p_value,
            "ci_low": primary.ci_low,
            "ci_high": primary.ci_high,
            "confidence": confidence,
            "direction": direction,
            "weeks_before": primary.early_n,
            "weeks_after": primary.late_n,
        },
        "validity": "descriptive post-event difference; 2000 placebo shows the same summer-to-autumn direction; not event-specific",
        "event_specific": False,
        "comparisons": comparisons_payload,
        "robustness": robustness_rows,
        "monthly": monthly.to_dict(orient="records"),
    }
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "finding.json").write_text(json.dumps(payload, indent=2))
    md = f"""# Finding

## Primary finding

The **{label}** {direction} after the 14 August 2001 CEO transition: from **{primary.early_mean:,.4f}** in the weeks before the event to **{primary.late_mean:,.4f}** afterward — a change of **{primary.difference:+,.4f}** ({primary.percent_change:+.1f}%). The event week is excluded; the first full post-event week starts 20 August.

- 95% bootstrap CI for the difference: **[{primary.ci_low:+,.4f}, {primary.ci_high:+,.4f}]**
- Mann–Whitney p-value: **{primary.p_value:.4g}**
- Weeks before/after (event week excluded): **{primary.early_n}/{primary.late_n}**
- Confidence: **{confidence}** (observational, weekly snapshots; see limits)

This is a change in the pattern of internal ties, not only a change in volume. It is descriptive: the no-crisis 2000 calendar shows the same summer-to-autumn direction, and a blinded graph-only change-point detector ranks August 2001 third, not first. It is not an event-specific predictor or a causal claim.

## Supporting monthly view

The monthly series is saved in `monthly_metrics.csv` and plotted in `monthly_network.png`.

| Month | Messages | Active nodes | Edges | Density | Reciprocity | Transitivity | Largest component |
|---|---:|---:|---:|---:|---:|---:|---:|
"""
    for row in monthly.itertuples(index=False):
        md += f"| {row.month} | {int(row.messages):,} | {int(row.active_nodes):,} | {int(row.edges):,} | {row.density:.4f} | {row.reciprocity:.4f} | {row.transitivity:.4f} | {row.largest_component_share:.1%} |\n"
    md += """
## Volume caveat

Internal message volume fell over the same period, but summer is a plausible
confounder: the weekly series declines from June, before the event. The
topology report in `topology_report.md` gives the seasonal view and treats
`messages` as a comparison, not the primary claim.
"""
    md += f"""
## Robustness

The same metric at three alternative split dates:

| Split | Difference | Change | p | Same direction |
|---|---:|---:|---:|---|
"""
    for row in robustness_rows:
        md += f"| {row['split']} | {row['difference']:+.4f} | {row['percent_change']:+.1f}% | {row['p_value']:.4g} | {row['same_direction']} |\n"
    md += """
See `comparisons.csv` for all metrics and `finding.json` for the full payload. The finding should not be read as proof that the CEO change caused the network change.

## Limits

- The corpus is an incomplete archive of senior staff, not a census of Enron.
- Missing messages, aliases and external recipients can bias degree and volume.
- Weekly snapshots are descriptive; the p-value is a rank test, not a causal identification strategy.
- Summer and late-year seasonality are shown, not fully adjusted away.
- The finding is about the observed email network, not private meetings or all communication.
"""
    (out / "finding.md").write_text(md)
    pd.DataFrame(comparisons_payload).to_csv(out / "comparisons.csv", index=False)
    return payload
