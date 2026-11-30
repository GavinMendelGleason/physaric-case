"""Dyad-level early-warning check for the executive neighborhood."""

from __future__ import annotations

from pathlib import Path
import warnings

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .events import EVENT_DATE
from .study import _exposure_sets

GROUPS = ("inner", "peripheral", "outside")
METRICS = ("active_dyads", "reciprocity", "alternation", "median_gap", "messages")


def _weekly_dyads(events: pd.DataFrame, year: int) -> pd.DataFrame:
    ev = events.loc[events["internal_edge"] & (events["sent_at"].dt.year == year)].copy()
    ev = ev.loc[ev["sender_id"] != ev["recipient_id"]].copy()
    event_date = pd.Timestamp(f"{year}-08-14", tz="UTC")
    exposed, _ = _exposure_sets(ev, event_date)
    ev["week"] = (ev["sent_at"] - pd.to_timedelta(ev["sent_at"].dt.day_of_week, unit="D")).dt.normalize()
    ev["a"] = ev[["sender_id", "recipient_id"]].min(axis=1)
    ev["b"] = ev[["sender_id", "recipient_id"]].max(axis=1)
    ev["direction"] = np.where(ev["sender_id"] < ev["recipient_id"], 1, -1)
    ev["group"] = np.where(
        ev["a"].isin(exposed) & ev["b"].isin(exposed),
        "inner",
        np.where(ev["a"].isin(exposed) | ev["b"].isin(exposed), "peripheral", "outside"),
    )
    ev = ev.sort_values(["a", "b", "sent_at"])
    ev["previous_direction"] = ev.groupby(["a", "b"])["direction"].shift(1)
    ev["turn"] = ev["previous_direction"].notna() & (ev["previous_direction"] != ev["direction"])
    ev["gap_days"] = ev.groupby(["a", "b"])["sent_at"].diff().dt.total_seconds() / 86400.0
    ev["response_gap"] = np.where(ev["turn"], ev["gap_days"], np.nan)
    dyads = (
        ev.groupby(["week", "a", "b", "group"])
        .agg(
            messages=("message_key", "nunique"),
            sent_forward=("direction", lambda x: int((x > 0).sum())),
            sent_back=("direction", lambda x: int((x < 0).sum())),
            turns=("turn", "sum"),
            median_gap=("response_gap", "median"),
        )
        .reset_index()
    )
    dyads["reciprocal"] = (dyads["sent_forward"] > 0) & (dyads["sent_back"] > 0)
    dyads["alternation"] = dyads["turns"] / (dyads["messages"] - 1).clip(lower=1)
    weekly = (
        dyads.groupby(["week", "group"])
        .agg(
            active_dyads=("a", "size"),
            reciprocal_dyads=("reciprocal", "sum"),
            messages=("messages", "sum"),
            alternation=("alternation", "mean"),
            median_gap=("median_gap", "median"),
        )
        .reset_index()
    )
    weekly["reciprocity"] = weekly["reciprocal_dyads"] / weekly["active_dyads"]
    weekly["year"] = year
    event_week = event_date - pd.to_timedelta(event_date.dayofweek, unit="D")
    weekly["offset"] = ((weekly["week"] - event_week).dt.days // 7).astype(int)
    return weekly


def build_dyad_study(events: pd.DataFrame, out: str | Path) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    frames = [_weekly_dyads(events, year) for year in (2000, 2001)]
    all_weeks = pd.concat(frames, ignore_index=True)
    all_weeks.to_csv(root / "dyad_weekly.csv", index=False)
    event = all_weeks.loc[all_weeks["offset"].between(-8, 8)].copy()
    event.to_csv(root / "dyad_event_study.csv", index=False)

    rows: list[dict[str, object]] = []
    for year in (2000, 2001):
        for group in GROUPS:
            q = event.loc[(event["year"] == year) & (event["group"] == group)]
            for metric in ("reciprocity", "alternation", "median_gap", "messages", "active_dyads"):
                pre = q.loc[q["offset"].between(-8, -1), metric]
                post = q.loc[q["offset"].between(0, 8), metric]
                rows.append(
                    {
                        "year": year,
                        "group": group,
                        "metric": metric,
                        "pre_mean": float(pre.mean()),
                        "post_mean": float(post.mean()),
                        "difference": float(post.mean() - pre.mean()),
                        "pre_weeks": len(pre),
                        "post_weeks": len(post),
                    }
                )
    did = pd.DataFrame(rows)
    did.to_csv(root / "dyad_did.csv", index=False)

    # A label-free pre-event comparison against the same calendar in 2000.
    # The event date is used only to choose the reported window.
    pre = did.loc[did["metric"].isin(["reciprocity", "alternation", "median_gap"])].copy()
    pre["baseline_2000"] = pre.groupby(["group", "metric"])["pre_mean"].transform(
        lambda s: float(s.iloc[0]) if len(s) else np.nan
    )
    pre["pre_diff_vs_2000"] = pre["pre_mean"] - pre["baseline_2000"]
    pre.to_csv(root / "dyad_pre_event.csv", index=False)

    plot_dyads(event, root / "dyad_event_study.png")
    write_report(did, pre, root / "dyad_study.md")
    return did


def plot_dyads(event: pd.DataFrame, path: str | Path) -> None:
    groups = {"inner": "#F59E0B", "peripheral": "#60A5FA", "outside": "#94A3B8"}
    fig, axes = plt.subplots(2, 2, figsize=(13, 7), dpi=160, sharex=True)
    panels = [
        (axes[0, 0], "reciprocity", "Reciprocal active dyads"),
        (axes[0, 1], "alternation", "Turn-taking rate"),
        (axes[1, 0], "median_gap", "Median response gap (days)"),
        (axes[1, 1], "messages", "Messages in the group"),
    ]
    for ax, metric, title in panels:
        for year, style in ((2000, ":"), (2001, "-")):
            for group, color in groups.items():
                q = event.loc[(event["year"] == year) & (event["group"] == group)].sort_values("offset")
                if q.empty:
                    continue
                ax.plot(q["offset"], q[metric], linestyle=style, marker="o", markersize=2.5, color=color,
                        label=f"{year} {group}")
        ax.axvline(0, color="#111827", linestyle="--", linewidth=1)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(alpha=0.22)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0, 0].legend(frameon=False, fontsize=7, ncol=2)
    for ax in axes[1]:
        ax.set_xlabel("weeks from event")
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def write_report(did: pd.DataFrame, pre: pd.DataFrame, path: str | Path) -> None:
    md = """# Dyad-level early-warning check

The dyad analysis distinguishes:

- **inner**: both endpoints had direct pre-event correspondence with Lay or Skilling;
- **peripheral**: exactly one endpoint did;
- **outside**: neither.

Ties are undirected dyads. `reciprocity` is the share of active dyads with
messages in both directions in the same week. `alternation` is the mean share
of adjacent messages that switch direction. `median_gap` is the median gap
between opposite-direction messages within a dyad-week. No message content is
used.

## Pre/post, +/- 8 weeks

| Year | Group | Metric | Pre | Post | Difference |
|---|---:|---|---:|---:|---:|
"""
    for row in did.itertuples(index=False):
        md += (
            f"| {row.year} | {row.group} | {row.metric} | {row.pre_mean:.4f} | "
            f"{row.post_mean:.4f} | {row.difference:+.4f} |\n"
        )
    md += """
## Pre-event window versus 2000

The event date is used only to select the reported window; the comparison is
still descriptive. A positive `pre_diff_vs_2000` means the 2001 pre-event
window was higher than the same calendar window in 2000.

| Group | Metric | 2001 pre | 2000 same window | Difference |
|---|---:|---:|---:|---:|
"""
    q = pre.loc[pre["year"] == 2001]
    for row in q.itertuples(index=False):
        md += (
            f"| {row.group} | {row.metric} | {row.pre_mean:.4f} | "
            f"{row.baseline_2000:.4f} | {row.pre_diff_vs_2000:+.4f} |\n"
        )
    md += """
## Reading

This is the closest thing to a dyad-level event-building check available from
headers alone. It is still post-hoc: the window, groups and metrics are chosen
after seeing the data. A real alarm would require a pre-registered threshold,
multiple events and an out-of-sample evaluation. The 2000 columns are a
calendar placebo, not a clean control for coverage or trend.
"""
    Path(path).write_text(md)
