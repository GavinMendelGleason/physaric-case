"""Temporal communication-network metrics.

The primary artefact is a monthly 2001 snapshot of the internal Enron graph.
A weekly view is also produced for period comparisons and confidence checks.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

from .events import SPLIT_DATE, clean_weekly
from .topology import (
    METRICS,
    TOPOLOGY_METRICS,
    edge_turnover,
    metrics_for_group,
    write_topology_outputs,
)

__all__ = [
    "METRICS",
    "TOPOLOGY_METRICS",
    "PeriodComparison",
    "compare_periods",
    "external_share",
    "monthly_metrics",
    "plot_monthly",
    "topology_report",
    "weekly_metrics",
]


@dataclass(frozen=True)
class PeriodComparison:
    metric: str
    early_mean: float
    late_mean: float
    difference: float
    percent_change: float
    p_value: float
    ci_low: float
    ci_high: float
    early_n: int
    late_n: int


def _internal_edges(events: pd.DataFrame) -> pd.DataFrame:
    return events.loc[events["internal_edge"]].copy()


def monthly_metrics(events: pd.DataFrame, years: tuple[int, ...] = (2001,)) -> pd.DataFrame:
    ev = _internal_edges(events)
    ev = ev.loc[ev["sent_at"].dt.year.isin(years)].copy()
    ev["month"] = ev["sent_at"].dt.strftime("%Y-%m")
    rows: list[dict[str, object]] = []
    for month, group in ev.groupby("month", sort=True):
        rows.append({"month": month, **metrics_for_group(group)})
    return pd.DataFrame(rows)


def long_monthly_metrics(events: pd.DataFrame) -> pd.DataFrame:
    """Monthly view spanning the usable Enron archive, not only 2001."""
    return monthly_metrics(events, years=(1999, 2000, 2001, 2002))


def weekly_metrics(events: pd.DataFrame, years: tuple[int, ...] = (2001,)) -> pd.DataFrame:
    ev = _internal_edges(events)
    ev = ev.loc[ev["sent_at"].dt.year.isin(years)].copy()
    # ISO week start (Monday) in UTC
    ev["week"] = (ev["sent_at"] - pd.to_timedelta(ev["sent_at"].dt.day_of_week, unit="D")).dt.normalize()
    rows: list[dict[str, object]] = []
    for week, group in ev.groupby("week", sort=True):
        rows.append({"week": week, **metrics_for_group(group)})
    return pd.DataFrame(rows)


def _bootstrap_ci(values: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    if len(values) == 0:
        return (float("nan"), float("nan"))
    idx = rng.integers(0, len(values), size=(n_boot, len(values)))
    means = values[idx].mean(axis=1)
    return (float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975)))


def compare_periods(
    weekly: pd.DataFrame,
    split: str = "2001-07-01",
    seed: int = 7,
    metrics: list[str] | None = None,
) -> list[PeriodComparison]:
    split_ts = pd.Timestamp(split, tz="UTC")
    early = weekly.loc[weekly["week"] < split_ts]
    late = weekly.loc[weekly["week"] >= split_ts]
    rng = np.random.default_rng(seed)
    comparisons: list[PeriodComparison] = []
    for metric in metrics or METRICS:
        a = early[metric].to_numpy(dtype=float)
        b = late[metric].to_numpy(dtype=float)
        if len(a) < 3 or len(b) < 3:
            continue
        diff = float(b.mean() - a.mean())
        pct = float(diff / a.mean() * 100.0) if a.mean() != 0 else float("nan")
        p = float(mannwhitneyu(a, b, alternative="two-sided").pvalue)
        # bootstrap the difference of means
        boot = []
        for _ in range(2000):
            boot.append(rng.choice(b, size=len(b), replace=True).mean() - rng.choice(a, size=len(a), replace=True).mean())
        ci_low, ci_high = float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))
        comparisons.append(
            PeriodComparison(
                metric=metric,
                early_mean=float(a.mean()),
                late_mean=float(b.mean()),
                difference=diff,
                percent_change=pct,
                p_value=p,
                ci_low=ci_low,
                ci_high=ci_high,
                early_n=len(a),
                late_n=len(b),
            )
        )
    return comparisons


def external_share(events: pd.DataFrame) -> pd.DataFrame:
    ev = events.loc[events["sent_at"].dt.year == 2001].copy()
    ev["month"] = ev["sent_at"].dt.strftime("%Y-%m")
    rows = []
    for month, group in ev.groupby("month", sort=True):
        rows.append(
            {
                "month": month,
                "internal_edges": int(group["internal_edge"].sum()),
                "external_edges": int((~group["internal_edge"]).sum()),
                "external_edge_share": float((~group["internal_edge"]).mean()),
            }
        )
    return pd.DataFrame(rows)


def topology_report(
    weekly: pd.DataFrame,
    monthly: pd.DataFrame,
    events: pd.DataFrame,
    out: str | Path,
    split: str = SPLIT_DATE,
) -> list[PeriodComparison]:
    """Compare topology separately from the volume series."""
    weekly = clean_weekly(weekly)
    comparisons = compare_periods(weekly, split=split, metrics=TOPOLOGY_METRICS)
    robustness: list[dict[str, object]] = []
    for alt in ["2001-06-01", SPLIT_DATE, "2001-10-01"]:
        alt_comps = compare_periods(
            weekly,
            split=alt,
            metrics=["reciprocity", "transitivity"],
        )
        by_metric = {c.metric: c for c in alt_comps}
        rec = by_metric.get("reciprocity")
        trans = by_metric.get("transitivity")
        if rec is None or trans is None:
            continue
        robustness.append(
            {
                "split": alt,
                "reciprocity_change": rec.percent_change,
                "reciprocity_p": rec.p_value,
                "transitivity_change": trans.percent_change,
                "transitivity_p": trans.p_value,
            }
        )
    turnover = edge_turnover(events, freq="W")
    write_topology_outputs(weekly, monthly, turnover, comparisons, out, robustness)
    return comparisons


def plot_long_monthly(monthly: pd.DataFrame, outdir: str | Path) -> None:
    import matplotlib.pyplot as plt

    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    if monthly.empty:
        return
    months = monthly["month"].tolist()
    x = list(range(len(months)))
    event_idx = months.index("2001-08") if "2001-08" in months else None
    fig, axes = plt.subplots(2, 3, figsize=(15, 7.2), dpi=150, sharex=True)
    panels = [
        (axes[0, 0], "messages", "Internal messages"),
        (axes[0, 1], "active_nodes", "Active internal nodes"),
        (axes[0, 2], "edges", "Distinct internal ties"),
        (axes[1, 0], "density", "Density"),
        (axes[1, 1], "reciprocity", "Reciprocity"),
        (axes[1, 2], "transitivity", "Transitivity"),
    ]
    for ax, col, title in panels:
        ax.plot(x, monthly[col], color="#129B62", marker="o", markersize=2.5, linewidth=1.5)
        if event_idx is not None:
            ax.axvline(event_idx, color="#F59E0B", linestyle="--", linewidth=1.5)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(axis="y", alpha=0.22)
        ax.spines[["top", "right"]].set_visible(False)
    # Density is strictly positive in the long view; log keeps the 1999 spike
    # and the 2000-2001 values on one readable axis.
    axes[1, 0].set_yscale("log")
    ticks = [i for i, m in enumerate(months) if m.endswith("-01") or m.endswith("-07")]
    axes[1, 0].set_xticks(ticks)
    axes[1, 0].set_xticklabels([months[i] for i in ticks], rotation=45, ha="right")
    for ax in axes[1, 1:]:
        ax.set_xticks(ticks)
        ax.set_xticklabels([months[i] for i in ticks], rotation=45, ha="right")
    fig.suptitle("Monthly internal network, 1999-2002 (headers only)", x=0.06, ha="left", fontweight="bold")
    fig.text(0.06, 0.925, "1999 is sparse; 2002 is partial. Orange line: 14 August 2001 event.", color="#64748B", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out / "monthly_network_long.png", bbox_inches="tight")
    plt.close(fig)


def plot_monthly(monthly: pd.DataFrame, outdir: str | Path) -> None:
    import matplotlib.pyplot as plt

    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    if monthly.empty:
        return
    plt.rcParams.update({"figure.dpi": 140, "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.5), sharex=True)
    x = range(len(monthly))
    labels = pd.to_datetime(monthly["month"]).dt.strftime("%b").tolist()
    for ax, col, title in [
        (axes[0, 0], "messages", "Internal messages"),
        (axes[0, 1], "active_nodes", "Active internal nodes"),
        (axes[1, 0], "degree_centralization", "Degree centralisation"),
        (axes[1, 1], "largest_component_share", "Largest component share"),
    ]:
        ax.plot(x, monthly[col], marker="o", color="#129B62", linewidth=1.7, markersize=3)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(axis="y", alpha=0.25)
    axes[1, 1].set_xticks(list(x))
    axes[1, 1].set_xticklabels(labels, rotation=45, ha="right")
    fig.suptitle("Enron internal communication network, 2001", x=0.06, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(out / "monthly_network.png", bbox_inches="tight")
    plt.close(fig)
