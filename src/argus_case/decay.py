"""Decay-weighted sliding-window structural terms.

Borrowed from Zenk & Stadtfeld (2010): a two-week half-life, a two-week
lookback, and local graph terms. This is a measurement layer, not a full ERGM.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import networkx as nx
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .events import EVENT_DATE

TERMS = ("reciprocity", "transitivity", "two_path", "two_in_star", "two_out_star", "weighted_reciprocity")


def build_decay_windows(
    events: pd.DataFrame,
    out: str | Path,
    years: tuple[int, ...] = (2000, 2001),
    lookback_days: int = 14,
    step_days: int = 7,
    half_life_days: float = 14.0,
    weight_mode: str = "uniform",
    stem: str = "decay_windows",
) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    ev = events.loc[
        events["internal_edge"]
        & events["sent_at"].dt.year.isin(years)
        & (events["sender_id"] != events["recipient_id"])
    ].copy()
    ev = ev.sort_values("sent_at").reset_index(drop=True)
    # Precompute message-level weights once; recomputing them inside every
    # window was the dominant cost for recipient-normalized variants.
    ev["recipient_count"] = ev.groupby("message_key")["message_key"].transform("size")
    if weight_mode == "to_cc":
        ev["event_weight"] = ev["recipient_type"].map({"to": 1.0, "cc": 0.5, "bcc": 0.25}).fillna(0.1)
    elif weight_mode == "recipient_norm":
        ev["event_weight"] = 1.0 / ev["recipient_count"]
    elif weight_mode == "uniform":
        ev["event_weight"] = 1.0
    else:
        raise ValueError(f"unknown weight_mode {weight_mode}")
    times = ev["sent_at"].dt.tz_convert(None).to_numpy(dtype="datetime64[ns]")
    start = pd.Timestamp(f"{min(years)}-01-07", tz="UTC")
    end = pd.Timestamp(f"{max(years)}-12-28", tz="UTC")
    dates = pd.date_range(start, end, freq=f"{step_days}D")
    rows: list[dict[str, object]] = []
    for window_end in dates:
        lo = window_end - pd.Timedelta(days=lookback_days)
        i = int(np.searchsorted(times, np.datetime64(lo.tz_convert(None))))
        j = int(np.searchsorted(times, np.datetime64(window_end.tz_convert(None))))
        chunk = ev.iloc[i:j]
        if chunk.empty:
            continue
        age_days = (window_end - chunk["sent_at"]).dt.total_seconds() / 86400.0
        weights = 0.5 ** (age_days / half_life_days)
        edges = (
            chunk.assign(weight=weights * chunk["event_weight"].to_numpy())
            .groupby(["sender_id", "recipient_id"], as_index=False)["weight"]
            .sum()
        )
        g = nx.DiGraph()
        g.add_nodes_from(pd.concat([chunk["sender_id"], chunk["recipient_id"]], ignore_index=True).unique())
        g.add_weighted_edges_from(zip(edges["sender_id"], edges["recipient_id"], edges["weight"]))
        h = nx.DiGraph()
        h.add_nodes_from(g.nodes())
        h.add_edges_from(g.edges())
        u = nx.Graph(h)
        in_deg = np.array([h.in_degree(n) for n in h.nodes()], dtype=float)
        out_deg = np.array([h.out_degree(n) for n in h.nodes()], dtype=float)
        total_weight = float(edges["weight"].sum())
        reciprocal_weight = 0.0
        for (a, b), w in edges.set_index(["sender_id", "recipient_id"])["weight"].items():
            rev = g.get_edge_data(b, a)
            if rev is not None:
                reciprocal_weight += min(float(w), float(rev["weight"]))
        rows.append(
            {
                "window_end": window_end,
                "events": len(chunk),
                "active_nodes": g.number_of_nodes(),
                "binary_edges": h.number_of_edges(),
                "weighted_edges": total_weight,
                "reciprocity": float(nx.reciprocity(h)) if h.number_of_edges() else 0.0,
                "transitivity": float(nx.transitivity(u)),
                "two_path": float(np.sum(in_deg * out_deg)),
                "two_in_star": float(np.sum(in_deg * (in_deg - 1) / 2)),
                "two_out_star": float(np.sum(out_deg * (out_deg - 1) / 2)),
                "weighted_reciprocity": reciprocal_weight / total_weight if total_weight else 0.0,
            }
        )
    df = pd.DataFrame(rows)
    df.to_csv(root / f"{stem}.csv", index=False)
    write_report(df, root / f"{stem}.md")
    plot_windows(df, root / f"{stem}.png")
    return df


def plot_windows(df: pd.DataFrame, path: str | Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(15, 7), dpi=160, sharex=True)
    event = pd.Timestamp(EVENT_DATE, tz="UTC")
    for ax, term in zip(axes.ravel(), TERMS):
        ax.plot(df["window_end"], df[term], color="#129B62", linewidth=1.5)
        ax.axvline(event, color="#F59E0B", linestyle="--", linewidth=1.4)
        ax.set_title(term.replace("_", " ").title(), loc="left", fontweight="bold")
        ax.grid(alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Two-week decay-weighted structural terms, 2000-2001", x=0.06, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def write_report(df: pd.DataFrame, path: str | Path) -> None:
    md = """# Decay-weighted sliding windows

Adapted from Zenk & Stadtfeld (2010):

- directed graph, each event adds to a tie;
- half-life 14 days;
- 14-day lookback;
- weekly window stride;
- binary terms from any edge present in the lookback;
- weighted reciprocity uses `min(w_ij, w_ji) / sum(w)`.

This is the measurement layer, not the full ERGM/DyNAM model.

| Term | 2000 pre | 2000 post | 2001 pre | 2001 post | 2000 mean | 2001 mean |
|---|---:|---:|---:|---:|---:|---:|
"""
    event = pd.Timestamp(EVENT_DATE, tz="UTC")
    for term in TERMS:
        d00 = df.loc[df["window_end"].dt.year == 2000, term]
        d01 = df.loc[df["window_end"].dt.year == 2001, term]
        pre00 = df.loc[(df["window_end"].dt.year == 2000) & (df["window_end"] < pd.Timestamp("2000-08-14", tz="UTC")), term]
        post00 = df.loc[(df["window_end"].dt.year == 2000) & (df["window_end"] >= pd.Timestamp("2000-08-14", tz="UTC")), term]
        pre = df.loc[(df["window_end"].dt.year == 2001) & (df["window_end"] < event), term]
        post = df.loc[(df["window_end"].dt.year == 2001) & (df["window_end"] >= event), term]
        md += f"| {term} | {pre00.mean():.4f} | {post00.mean():.4f} | {pre.mean():.4f} | {post.mean():.4f} | {d00.mean():.4f} | {d01.mean():.4f} |\n"
    md += """
The 2000 columns are a calendar placebo. The binary terms are sensitive to the
lookback and to coverage; the half-life is borrowed from a student project and
is not tuned for Enron. Treat trajectories as descriptive.
"""
    Path(path).write_text(md)
