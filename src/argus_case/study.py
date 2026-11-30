"""Defensibility controls: fixed cohort, exposure, degree-preserving nulls."""

from __future__ import annotations

from pathlib import Path
import warnings

import matplotlib
import networkx as nx
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .events import EVENT_DATE, SPLIT_DATE, clean_weekly
from .network import compare_periods, weekly_metrics

CONTROL_METRICS = ["messages", "active_nodes", "edges", "density", "avg_degree", "reciprocity", "transitivity"]


def _week(ev: pd.DataFrame) -> pd.Series:
    return (ev["sent_at"] - pd.to_timedelta(ev["sent_at"].dt.day_of_week, unit="D")).dt.normalize()


def fixed_cohort(events: pd.DataFrame, out: str | Path) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    ev = events.loc[events["internal_edge"] & (events["sent_at"].dt.year == 2001)].copy()
    ev["week"] = _week(ev)
    event_week = pd.Timestamp("2001-08-13", tz="UTC")
    before = ev.loc[ev["week"] < event_week]
    after = ev.loc[ev["week"] >= pd.Timestamp(SPLIT_DATE, tz="UTC")]
    before_people = set(before["sender_id"]) | set(before["recipient_id"])
    after_people = set(after["sender_id"]) | set(after["recipient_id"])
    cohort = before_people & after_people
    full = set(ev["sender_id"]) | set(ev["recipient_id"])
    rows: list[dict[str, object]] = []
    for label, people in (("full", full), ("fixed", cohort)):
        sub = ev.loc[ev["sender_id"].isin(people) & ev["recipient_id"].isin(people)].copy()
        weekly = clean_weekly(weekly_metrics(sub))
        for c in compare_periods(weekly, split=SPLIT_DATE, metrics=CONTROL_METRICS):
            rows.append(
                {
                    "scope": label,
                    "people": len(people),
                    "metric": c.metric,
                    "early_mean": c.early_mean,
                    "late_mean": c.late_mean,
                    "difference": c.difference,
                    "percent_change": c.percent_change,
                    "p_value": c.p_value,
                    "ci_low": c.ci_low,
                    "ci_high": c.ci_high,
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(root / "fixed_cohort.csv", index=False)
    md = """# Fixed-cohort check

The fixed cohort contains people active both before 14 August 2001 and from
20 August 2001 onward. Edges are retained only when both endpoints are in the
cohort, so new joiners and people who disappear cannot drive the comparison.

| Scope | People | Metric | Before | After | Change | p |
|---|---:|---|---:|---:|---:|---:|
"""
    for row in df.itertuples(index=False):
        md += (
            f"| {row.scope} | {row.people:,} | {row.metric} | {row.early_mean:.4f} | "
            f"{row.late_mean:.4f} | {row.percent_change:+.1f}% | {row.p_value:.3g} |\n"
        )
    md += """
The fixed cohort is a coverage control, not a causal estimate. If a result
disappears here, coverage/composition is a serious alternative explanation.
"""
    (root / "fixed_cohort.md").write_text(md)
    return df


def _exposure_sets(ev: pd.DataFrame, event_date: pd.Timestamp) -> tuple[set[str], set[str]]:
    pre = ev.loc[ev["sent_at"] < event_date]
    contacts = pre.loc[pre["sender_exec"] | pre["recipient_exec"]].copy()
    exec_ids = set(contacts.loc[contacts["sender_exec"], "sender_id"]) | set(
        contacts.loc[contacts["recipient_exec"], "recipient_id"]
    )
    exposed: set[str] = set()
    for row in contacts.itertuples(index=False):
        if row.sender_exec:
            exposed.add(row.recipient_id)
        if row.recipient_exec:
            exposed.add(row.sender_id)
    exposed -= exec_ids
    everyone = set(ev["sender_id"]) | set(ev["recipient_id"])
    return exposed, everyone - exposed - exec_ids


def exposure_event_study(events: pd.DataFrame, out: str | Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    did_rows: list[dict[str, object]] = []
    for year in (2000, 2001):
        ev = events.loc[events["internal_edge"] & (events["sent_at"].dt.year == year)].copy()
        ev["week"] = _week(ev)
        event_date = pd.Timestamp(f"{year}-08-14", tz="UTC")
        event_week = event_date - pd.to_timedelta(event_date.dayofweek, unit="D")
        exposed, unexposed = _exposure_sets(ev, event_date)
        s = ev[["week", "message_key", "sender_id"]].rename(columns={"sender_id": "person_id"})
        r = ev[["week", "message_key", "recipient_id"]].rename(columns={"recipient_id": "person_id"})
        people = pd.concat([s, r], ignore_index=True)
        people = people.loc[people["person_id"].isin(exposed | unexposed)].copy()
        people["group"] = np.where(people["person_id"].isin(exposed), "exposed", "unexposed")
        weekly = (
            people.groupby(["week", "group"])
            .agg(messages=("message_key", "nunique"), active=("person_id", "nunique"))
            .reset_index()
        )
        weekly["per_person"] = weekly["messages"] / weekly["active"]
        weekly["offset"] = ((weekly["week"] - event_week).dt.days // 7).astype(int)
        weekly["year"] = year
        rows.extend(weekly.to_dict(orient="records"))
        for group in ("exposed", "unexposed"):
            q = weekly.loc[weekly["group"] == group]
            pre = q.loc[q["offset"].between(-8, -1), "per_person"]
            post = q.loc[q["offset"].between(0, 8), "per_person"]
            did_rows.append(
                {
                    "year": year,
                    "group": group,
                    "pre_mean": float(pre.mean()),
                    "post_mean": float(post.mean()),
                    "difference": float(post.mean() - pre.mean()),
                }
            )
    data = pd.DataFrame(rows)
    data.to_csv(root / "exposure_event_study.csv", index=False)
    did = pd.DataFrame(did_rows)
    did.to_csv(root / "exposure_did.csv", index=False)
    plot_exposure(data, root / "exposure_event_study.png")
    md = """# Exposure event study

Exposure is direct internal correspondence with Kenneth Lay or Jeff Skilling
before 14 August of the same year. Executives themselves are excluded. The
outcome is messages per active person per week, within +/- 8 weeks of the
event week; event week 0 contains the event.

| Year | Group | Pre -8..-1 | Post 0..8 | Difference |
|---|---:|---:|---:|---:|
"""
    for row in did.itertuples(index=False):
        md += f"| {row.year} | {row.group} | {row.pre_mean:.3f} | {row.post_mean:.3f} | {row.difference:+.3f} |\n"
    md += """
The 2000 row is a no-crisis placebo with the same exposure rule. Exposure is
derived from headers only; no message content is used.
"""
    (root / "exposure_study.md").write_text(md)
    return data, did


def plot_exposure(data: pd.DataFrame, path: str | Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), dpi=160, sharey=True)
    for ax, year in zip(axes, (2000, 2001)):
        q = data.loc[data["year"] == year]
        for group, color in (("exposed", "#F59E0B"), ("unexposed", "#129B62")):
            part = q.loc[q["group"] == group].sort_values("offset")
            ax.plot(part["offset"], part["per_person"], marker="o", color=color, label=group)
        ax.axvline(0, color="#94A3B8", linestyle="--", linewidth=1)
        ax.set_title(f"{year}{' — no crisis' if year == 2000 else ' — event year'}", loc="left", fontweight="bold")
        ax.set_xlabel("weeks from event")
        ax.grid(alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("messages / active person / week")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def degree_null(events: pd.DataFrame, out: str | Path, reps: int = 20) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    periods = {
        "before": ("2001-01-01", "2001-08-13"),
        "after": ("2001-08-20", "2002-01-01"),
    }
    for name, (start, end) in periods.items():
        lo, hi = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
        ev = events.loc[
            events["internal_edge"]
            & (events["sent_at"] >= lo)
            & (events["sent_at"] < hi)
            & (events["sent_at"].dt.year == 2001)
        ]
        d = nx.DiGraph()
        d.add_edges_from((s, r) for s, r in zip(ev["sender_id"], ev["recipient_id"]) if s != r)
        u = nx.Graph(d)
        observed = {
            "reciprocity": float(nx.reciprocity(d)) if d.number_of_edges() else 0.0,
            "transitivity": float(nx.transitivity(u)),
            "clustering": float(nx.average_clustering(u)),
        }
        in_deg = [d.in_degree(n) for n in d.nodes()]
        out_deg = [d.out_degree(n) for n in d.nodes()]
        und_deg = [u.degree(n) for n in u.nodes()]
        nulls: dict[str, list[float]] = {k: [] for k in observed}
        for seed in range(reps):
            nd = nx.directed_configuration_model(in_deg, out_deg, seed=seed)
            nd = nx.DiGraph((a, b) for a, b in nd.edges() if a != b)
            nu = nx.Graph(nd)
            nulls["reciprocity"].append(float(nx.reciprocity(nd)) if nd.number_of_edges() else 0.0)
            nulls["transitivity"].append(float(nx.transitivity(nu)))
            nulls["clustering"].append(float(nx.average_clustering(nu)))
        for metric, observed_value in observed.items():
            values = np.array(nulls[metric], dtype=float)
            mean = float(values.mean()) if len(values) else float("nan")
            sd = float(values.std(ddof=1)) if len(values) > 1 else float("nan")
            z = (observed_value - mean) / sd if sd and np.isfinite(sd) and sd > 0 else float("nan")
            rows.append(
                {
                    "period": name,
                    "metric": metric,
                    "observed": observed_value,
                    "null_mean": mean,
                    "null_sd": sd,
                    "z": z,
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(root / "degree_null.csv", index=False)
    md = """# Degree-preserving nulls

The null uses the directed configuration model with the observed in/out-degree
sequences, then simplifies parallel edges and removes self-loops. It preserves
the degree sequence, not the observed clustering.

| Period | Metric | Observed | Null mean | Null SD | z |
|---|---:|---:|---:|---:|---:|
"""
    for row in df.itertuples(index=False):
        md += (
            f"| {row.period} | {row.metric} | {row.observed:.4f} | {row.null_mean:.4f} | "
            f"{row.null_sd:.4f} | {row.z:+.2f} |\n"
        )
    md += """
A large z means the observed value is unusual relative to degree alone. It
does not identify an event cause.
"""
    (root / "degree_null.md").write_text(md)
    return df
