"""Topology measures for the internal Enron communication graph.

Volume is seasonally confounded; these metrics ask whether the *shape* of the
internal graph changed.  The definitions are mirrored in `lean/GraphMetrics.lean`.
"""

from __future__ import annotations

from pathlib import Path
import warnings

import networkx as nx
import numpy as np
import pandas as pd

from .events import SPLIT_DATE

TOPOLOGY_METRICS = [
    "active_nodes",
    "edges",
    "density",
    "avg_degree",
    "largest_component_share",
    "degree_centralization",
    "avg_clustering",
    "transitivity",
    "degree_assortativity",
    "max_k_core",
    "degree_gini",
    "reciprocity",
]

# A finding is about an organizational change, not only a raw count.
METRICS = ["messages"] + TOPOLOGY_METRICS


def build_graphs(group: pd.DataFrame) -> tuple[nx.Graph, nx.DiGraph]:
    """Build undirected and directed simple graphs from one period."""
    g = nx.Graph()
    dg = nx.DiGraph()
    nodes = pd.unique(pd.concat([group["sender_id"], group["recipient_id"]], ignore_index=True))
    g.add_nodes_from(nodes)
    dg.add_nodes_from(nodes)
    for (sender, recipient), count in group.groupby(["sender_id", "recipient_id"], sort=False).size().items():
        # Identity resolution can merge two addresses of one person.  The
        # communication is real, but it is not a graph edge.
        if sender == recipient:
            continue
        g.add_edge(sender, recipient, weight=int(count))
        dg.add_edge(sender, recipient, weight=int(count))
    return g, dg


def degree_gini(g: nx.Graph) -> float:
    n = g.number_of_nodes()
    if n == 0:
        return 0.0
    values = np.array(sorted(dict(g.degree()).values()), dtype=float)
    total = values.sum()
    if total == 0:
        return 0.0
    ranks = np.arange(1, n + 1)
    return float((2 * ranks - n - 1).dot(values) / (n * total))


def degree_centralization(g: nx.Graph) -> float:
    n = g.number_of_nodes()
    if n <= 2:
        return 0.0
    degrees = dict(g.degree())
    largest = max(degrees.values(), default=0)
    return float(sum(largest - d for d in degrees.values()) / ((n - 1) * (n - 2)))


def graph_metrics(g: nx.Graph, dg: nx.DiGraph) -> dict[str, float]:
    n = g.number_of_nodes()
    m = g.number_of_edges()
    if n == 0:
        return {metric: 0.0 for metric in TOPOLOGY_METRICS}
    degrees = dict(g.degree())
    components = list(nx.connected_components(g)) if n else []
    largest = max((len(c) for c in components), default=0) / n
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            assortativity = float(nx.degree_assortativity_coefficient(g)) if m else float("nan")
    except (nx.NetworkXError, ZeroDivisionError, ValueError):
        assortativity = float("nan")
    try:
        reciprocity = float(nx.reciprocity(dg)) if dg.number_of_edges() else 0.0
    except (nx.NetworkXError, ZeroDivisionError, ValueError):
        reciprocity = float("nan")
    return {
        "active_nodes": float(n),
        "edges": float(m),
        "density": float(nx.density(g)) if n > 1 else 0.0,
        "avg_degree": float(sum(degrees.values()) / n),
        "largest_component_share": float(largest),
        "degree_centralization": degree_centralization(g),
        "avg_clustering": float(nx.average_clustering(g)),
        "transitivity": float(nx.transitivity(g)),
        "degree_assortativity": assortativity,
        "max_k_core": float(max(nx.core_number(g).values(), default=0)),
        "degree_gini": degree_gini(g),
        "reciprocity": reciprocity,
    }


def metrics_for_group(group: pd.DataFrame) -> dict[str, float]:
    g, dg = build_graphs(group)
    return {
        "messages": float(group["message_key"].nunique()),
        **graph_metrics(g, dg),
    }


def seasonal_summary(weekly: pd.DataFrame) -> pd.DataFrame:
    """Means for pre-summer, summer, post-event and late 2001."""
    periods = [
        ("pre_summer", "2001-01-01", "2001-06-01"),
        ("summer", "2001-06-01", SPLIT_DATE),
        ("post", SPLIT_DATE, "2001-11-01"),
        ("late", "2001-11-01", "2002-01-01"),
    ]
    rows: list[dict[str, object]] = []
    for name, start, end in periods:
        lo = pd.Timestamp(start, tz="UTC")
        hi = pd.Timestamp(end, tz="UTC")
        q = weekly.loc[(weekly["week"] >= lo) & (weekly["week"] < hi)]
        row: dict[str, object] = {"period": name, "start": start, "end": end, "weeks": len(q)}
        for metric in TOPOLOGY_METRICS:
            row[metric] = float(q[metric].mean()) if not q.empty else float("nan")
        rows.append(row)
    return pd.DataFrame(rows)


def edge_turnover(events: pd.DataFrame, freq: str = "W") -> pd.DataFrame:
    """Jaccard stability of undirected internal ties between adjacent periods."""
    ev = events.loc[events["internal_edge"] & (events["sent_at"].dt.year == 2001)].copy()
    if ev.empty:
        return pd.DataFrame(columns=["period", "new_edges", "dropped_edges", "jaccard"])
    if freq == "W":
        ev["period"] = (ev["sent_at"] - pd.to_timedelta(ev["sent_at"].dt.day_of_week, unit="D")).dt.normalize()
    else:
        ev["period"] = ev["sent_at"].dt.strftime("%Y-%m")
    sets: dict[object, set[tuple[str, str]]] = {}
    for period, group in ev.groupby("period", sort=True):
        sets[period] = {
            (str(s), str(r))
            for s, r in zip(group["sender_id"], group["recipient_id"])
            if s != r
        }
    rows: list[dict[str, object]] = []
    ordered = sorted(sets)
    for previous, current in zip(ordered, ordered[1:]):
        before, after = sets[previous], sets[current]
        union = before | after
        rows.append(
            {
                "period": current,
                "new_edges": len(after - before),
                "dropped_edges": len(before - after),
                "jaccard": float(len(before & after) / len(union)) if union else 1.0,
            }
        )
    return pd.DataFrame(rows)


def write_topology_outputs(
    weekly: pd.DataFrame,
    monthly: pd.DataFrame,
    turnover: pd.DataFrame,
    comparisons: list,
    out: str | Path,
    robustness: list[dict[str, object]] | None = None,
) -> None:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    seasonal = seasonal_summary(weekly)
    seasonal.to_csv(root / "seasonal_topology.csv", index=False)
    turnover.to_csv(root / "edge_turnover.csv", index=False)
    comp_rows = [
        {
            "metric": c.metric,
            "early_mean": c.early_mean,
            "late_mean": c.late_mean,
            "difference": c.difference,
            "percent_change": c.percent_change,
            "p_value": c.p_value,
            "ci_low": c.ci_low,
            "ci_high": c.ci_high,
        }
        for c in comparisons
    ]
    pd.DataFrame(comp_rows).to_csv(root / "topology_comparisons.csv", index=False)

    md = """# Topology report

Volume is seasonally confounded: the weekly message count falls through the
summer, and the August split is not a clean natural experiment. The graph
measures below ask whether the internal network's *shape* changed, independent
of how much mail was sent.

## Pre/post event

Enron's press release is dated Tuesday, 14 August 2001. The week of 13 August
contains the event and is excluded; the first full post-event week starts on
20 August.

| Metric | Before | After | Change | p | 95% CI |
|---|---:|---:|---:|---:|---|
"""
    for c in sorted(comparisons, key=lambda c: abs(c.percent_change), reverse=True):
        md += (
            f"| {c.metric} | {c.early_mean:.4f} | {c.late_mean:.4f} | "
            f"{c.percent_change:+.1f}% | {c.p_value:.3g} | "
            f"[{c.ci_low:+.4f}, {c.ci_high:+.4f}] |\n"
        )
    md += """
## Seasonal view

| Period | Weeks | Reciprocity | Transitivity | Density | Avg degree | Degree Gini |
|---|---:|---:|---:|---:|---:|---:|
"""
    for row in seasonal.itertuples(index=False):
        md += (
            f"| {row.period} | {int(row.weeks)} | {row.reciprocity:.4f} | "
            f"{row.transitivity:.4f} | {row.density:.4f} | {row.avg_degree:.3f} | "
            f"{row.degree_gini:.4f} |\n"
        )
    md += f"""
## Split sensitivity

| Split | Reciprocity change | p | Transitivity change | p |
|---|---:|---:|---:|---:|
"""
    for row in robustness or []:
        md += (
            f"| {row['split']} | {row['reciprocity_change']:+.1f}% | "
            f"{row['reciprocity_p']:.4g} | {row['transitivity_change']:+.1f}% | "
            f"{row['transitivity_p']:.4g} |\n"
        )
    md += f"""
## Tie turnover

`edge_turnover.csv` reports adjacent-period Jaccard overlap of internal
undirected ties. Mean weekly Jaccard: **{turnover["jaccard"].mean():.3f}**;
mean new ties per week: **{turnover["new_edges"].mean():.0f}**; mean dropped:
**{turnover["dropped_edges"].mean():.0f}**.

## Reading

- `density`, `avg_degree`, `max_k_core` and `degree_gini` are size/shape controls;
  if they stay flat while `reciprocity` or `transitivity` moves, the change is
  relational rather than simply more people or more mail.
- `reciprocity` is directed: the share of internal arcs whose reverse also exists.
- `transitivity` is undirected: the share of open two-paths that close into triangles.
- The June split is a seasonal/placebo check; if reciprocity is already moving by
  June, the August timing is not clean. The table above makes that visible.
- These are observational and weekly; the summer/autumn pattern is shown rather
  than adjusted away. Do not read the August split as causal identification.
- The Lean package formalises the shared definitions and proves basic
  invariants; the Python implementation is the empirical instrument.
"""
    (root / "topology_report.md").write_text(md)
