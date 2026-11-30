"""Temporal communication-network metrics.

The primary artefact is a monthly 2001 snapshot of the internal Enron graph.
A weekly view is also produced for period comparisons and confidence checks.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

METRICS = [
    "messages",
    "active_nodes",
    "edges",
    "density",
    "avg_degree",
    "largest_component_share",
    "degree_centralization",
    "avg_clustering",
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


def _graph_metrics(g: nx.Graph, message_count: int) -> dict[str, float]:
    n = g.number_of_nodes()
    m = g.number_of_edges()
    if n == 0:
        return {
            "messages": float(message_count),
            "active_nodes": 0,
            "edges": 0,
            "density": 0.0,
            "avg_degree": 0.0,
            "largest_component_share": 0.0,
            "degree_centralization": 0.0,
            "avg_clustering": 0.0,
        }
    degrees = dict(g.degree())
    max_degree = max(degrees.values()) if degrees else 0
    if n > 2:
        centralization = sum(max_degree - d for d in degrees.values()) / ((n - 1) * (n - 2))
    else:
        centralization = 0.0
    if m:
        largest = max(len(c) for c in nx.connected_components(g)) / n
        clustering = nx.average_clustering(g)
    else:
        largest = 0.0
        clustering = 0.0
    return {
        "messages": float(message_count),
        "active_nodes": float(n),
        "edges": float(m),
        "density": float(nx.density(g)) if n > 1 else 0.0,
        "avg_degree": float(sum(degrees.values()) / n),
        "largest_component_share": float(largest),
        "degree_centralization": float(centralization),
        "avg_clustering": float(clustering),
    }


def _internal_edges(events: pd.DataFrame) -> pd.DataFrame:
    return events.loc[events["internal_edge"]].copy()


def monthly_metrics(events: pd.DataFrame) -> pd.DataFrame:
    ev = _internal_edges(events)
    ev = ev.loc[ev["sent_at"].dt.year == 2001].copy()
    ev["month"] = ev["sent_at"].dt.strftime("%Y-%m")
    rows: list[dict[str, object]] = []
    for month, group in ev.groupby("month", sort=True):
        messages = group["message_key"].nunique()
        edge_counts = group.groupby(["sender_id", "recipient_id"], sort=False).size()
        g = nx.Graph()
        g.add_nodes_from(group["sender_id"].unique())
        g.add_nodes_from(group["recipient_id"].unique())
        g.add_weighted_edges_from((s, r, int(c)) for (s, r), c in edge_counts.items())
        metrics = _graph_metrics(g, messages)
        rows.append({"month": month, **metrics})
    return pd.DataFrame(rows)


def weekly_metrics(events: pd.DataFrame) -> pd.DataFrame:
    ev = _internal_edges(events)
    ev = ev.loc[ev["sent_at"].dt.year == 2001].copy()
    # ISO week start (Monday) in UTC
    ev["week"] = (ev["sent_at"] - pd.to_timedelta(ev["sent_at"].dt.day_of_week, unit="D")).dt.normalize()
    rows: list[dict[str, object]] = []
    for week, group in ev.groupby("week", sort=True):
        messages = group["message_key"].nunique()
        edge_counts = group.groupby(["sender_id", "recipient_id"], sort=False).size()
        g = nx.Graph()
        g.add_nodes_from(group["sender_id"].unique())
        g.add_nodes_from(group["recipient_id"].unique())
        g.add_weighted_edges_from((s, r, int(c)) for (s, r), c in edge_counts.items())
        metrics = _graph_metrics(g, messages)
        rows.append({"week": week, **metrics})
    return pd.DataFrame(rows)


def _bootstrap_ci(values: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    if len(values) == 0:
        return (float("nan"), float("nan"))
    idx = rng.integers(0, len(values), size=(n_boot, len(values)))
    means = values[idx].mean(axis=1)
    return (float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975)))


def compare_periods(weekly: pd.DataFrame, split: str = "2001-07-01", seed: int = 7) -> list[PeriodComparison]:
    split_ts = pd.Timestamp(split, tz="UTC")
    early = weekly.loc[weekly["week"] < split_ts]
    late = weekly.loc[weekly["week"] >= split_ts]
    rng = np.random.default_rng(seed)
    comparisons: list[PeriodComparison] = []
    for metric in METRICS:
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
