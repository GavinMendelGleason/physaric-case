"""Re-identification risk checks for the pseudonymised output."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class KAnonymity:
    n_people: int
    n_classes: int
    min_k: int
    people_below_5: int
    share_below_5: float
    largest_class: int


def person_features(events: pd.DataFrame) -> pd.DataFrame:
    ev = events.loc[events["sent_at"].dt.year == 2001].copy()
    ev["month"] = ev["sent_at"].dt.strftime("%Y-%m")
    sent = ev[["sender_id", "recipient_id", "message_key", "month", "internal_edge"]].rename(
        columns={"sender_id": "person_id", "recipient_id": "peer_id"}
    )
    sent["direction"] = "sent"
    recv = ev[["recipient_id", "sender_id", "message_key", "month", "internal_edge"]].rename(
        columns={"recipient_id": "person_id", "sender_id": "peer_id"}
    )
    recv["direction"] = "received"
    both = pd.concat([sent, recv], ignore_index=True)
    first = both.groupby("person_id")["month"].min().rename("first_month")
    last = both.groupby("person_id")["month"].max().rename("last_month")
    feat = both.groupby("person_id").agg(
        messages=("message_key", "nunique"),
        sends=("direction", lambda s: int((s == "sent").sum())),
        receives=("direction", lambda s: int((s == "received").sum())),
        degree=("peer_id", "nunique"),
        active_months=("month", "nunique"),
        internal_edges=("internal_edge", "sum"),
        total_edges=("internal_edge", "size"),
    )
    feat = feat.join(first).join(last)
    feat["internal_ratio"] = feat["internal_edges"] / feat["total_edges"]
    feat["first_quarter"] = feat["first_month"].str[:4] + "Q" + ((feat["first_month"].str[5:7].astype(int) - 1) // 3 + 1).astype(str)
    feat["last_quarter"] = feat["last_month"].str[:4] + "Q" + ((feat["last_month"].str[5:7].astype(int) - 1) // 3 + 1).astype(str)
    return feat.reset_index()


def _bin(series: pd.Series, q: int = 5) -> pd.Series:
    try:
        return pd.qcut(series, q=q, duplicates="drop").astype(str)
    except ValueError:
        return pd.Series(["all"] * len(series), index=series.index)


def k_anonymity(features: pd.DataFrame, mitigated: bool = False) -> KAnonymity:
    f = features.copy()
    if mitigated:
        f = f.loc[f["messages"] >= 20].copy()
        f["msg_bin"] = _bin(f["messages"], 3)
        f["degree_bin"] = _bin(f["degree"], 3)
        f["active_bin"] = _bin(f["active_months"], 2)
        f["internal_bin"] = _bin(f["internal_ratio"], 2)
        f["first_bin"] = f["first_quarter"]
        f["last_bin"] = f["last_quarter"]
    else:
        f["msg_bin"] = _bin(f["messages"], 5)
        f["degree_bin"] = _bin(f["degree"], 5)
        f["active_bin"] = _bin(f["active_months"], 3)
        f["internal_bin"] = _bin(f["internal_ratio"], 3)
        f["first_bin"] = f["first_month"]
        f["last_bin"] = f["last_month"]
    keys = ["msg_bin", "degree_bin", "active_bin", "internal_bin", "first_bin", "last_bin"]
    sizes = f.groupby(keys, dropna=False).size()
    below = sizes[sizes < 5].sum()
    return KAnonymity(
        n_people=len(f),
        n_classes=len(sizes),
        min_k=int(sizes.min()) if len(sizes) else 0,
        people_below_5=int(below),
        share_below_5=float(below / len(f)) if len(f) else 0.0,
        largest_class=int(sizes.max()) if len(sizes) else 0,
    )


def activity_uniqueness(
    events: pd.DataFrame,
    *,
    retained_only: bool = False,
    quarterly: bool = False,
) -> float:
    """Share of people whose binned activity vector is unique.

    ``retained_only`` restricts to people with at least 20 messages, matching
    the mitigated k-anonymity cohort. ``quarterly`` coarsens the vector.
    """
    ev = events.loc[events["sent_at"].dt.year == 2001].copy()
    ev["month"] = ev["sent_at"].dt.strftime("%Y-%m")
    sent = ev[["sender_id", "month", "message_key"]].rename(columns={"sender_id": "person_id"})
    recv = ev[["recipient_id", "month", "message_key"]].rename(columns={"recipient_id": "person_id"})
    both = pd.concat([sent, recv], ignore_index=True)
    if quarterly:
        both["month"] = both["month"].str[:4] + "Q" + (
            (both["month"].str[5:7].astype(int) - 1) // 3 + 1
        ).astype(str)
    counts = both.groupby(["person_id", "month"])["message_key"].nunique().unstack(fill_value=0)
    if retained_only:
        counts = counts.loc[counts.sum(axis=1) >= 20]
    if len(counts) == 0:
        return 0.0
    unique = counts.apply(lambda row: tuple(row.tolist()), axis=1).nunique()
    return float(unique / len(counts))


def scan_for_raw_email(events: pd.DataFrame) -> int:
    text = events.select_dtypes(include=["object", "string"]).astype(str)
    return int(text.apply(lambda col: col.str.contains(r"[^@\s]+@[^@\s]+", regex=True)).sum().sum())


def build_risk_report(events: pd.DataFrame, out: str | Path) -> str:
    feats = person_features(events)
    raw = k_anonymity(feats, mitigated=False)
    mit = k_anonymity(feats, mitigated=True)
    exact_all = activity_uniqueness(events)
    exact_retained = activity_uniqueness(events, retained_only=True)
    quarter_all = activity_uniqueness(events, quarterly=True)
    quarter_retained = activity_uniqueness(events, retained_only=True, quarterly=True)
    raw_emails = scan_for_raw_email(events)
    report = f"""# Re-identification risk

## Result

The pseudonymised event table contains **{raw_emails}** email-shaped strings. It contains no raw email addresses by construction; this scan is a guard against accidental leakage.

| Check | Unmitigated | Mitigated |
|---|---:|---:|
| People | {raw.n_people:,} | {mit.n_people:,} |
| Equivalence classes | {raw.n_classes:,} | {mit.n_classes:,} |
| Minimum k | {raw.min_k} | {mit.min_k} |
| People in classes below k=5 | {raw.people_below_5:,} ({raw.share_below_5:.1%}) | {mit.people_below_5:,} ({mit.share_below_5:.1%}) |
| Largest class | {raw.largest_class:,} | {mit.largest_class:,} |
| Monthly activity fingerprint uniquely identifies | {exact_all:.1%} | {exact_retained:.1%} |
| Quarterly activity fingerprint uniquely identifies | {quarter_all:.1%} | {quarter_retained:.1%} |

The unmitigated column covers all {raw.n_people:,} people. The mitigated column covers only the {
        mit.n_people:,} people retained by the minimum-activity threshold, so its percentages are not a
population-wide comparison. Within that retained cohort, coarsening monthly activity to quarters
lowers the share whose activity vector is unique from {exact_retained:.1%} to {quarter_retained:.1%}.

## Method

The quasi-identifiers are: message volume, degree, active months, internal-edge ratio, first active month and last active month. Bins are quantile-based. The unmitigated view uses monthly first/last activity; the mitigated view uses quarter-level first/last activity, coarser bins, suppresses people with fewer than 20 messages, and aggregates monthly activity to quarters.

## What this means

Even without names, communication behaviour is a fingerprint. The exact monthly activity vector is highly identifying; a customer-facing release should not publish person-level monthly activity at full resolution. Coarsening to quarters reduces activity-vector uniqueness in the retained cohort, but the minimum k is still {
        mit.min_k}; this is not a release guarantee. A real release needs a suppression/k-threshold policy and, for customer data, differential privacy or aggregation-only release.

## Tests an adversary could run

1. **Direct identifier scan** — search output for raw emails, names, domains and message IDs.
2. **Activity-vector linkage** — match a target's monthly message counts to the pseudonymised table.
3. **Quasi-identifier linkage** — match degree, volume, active period and internal/external ratio against public information.
4. **Graph-structure linkage** — use distinctive correspondent degree patterns or rare edge timestamps.

## Mitigations in this repo

- Headers only; Subject, folders, file names and bodies never parsed.
- Keyed HMAC pseudonyms; no reversible map is written.
- Person-level output contains pseudonymous IDs, not names, emails or raw domains.
- The risk report recommends quarter-level time, coarser bins, a minimum-activity threshold and aggregation before external release.

## Limits

This is a risk assessment, not a formal privacy proof. The Enron corpus is public and famous; any person-level release should be treated as re-identifiable under linkage. For real customer data, the release boundary should be aggregate-only or differentially private, with a DPIA and works-council review.
"""
    Path(out).write_text(report)
    return report
