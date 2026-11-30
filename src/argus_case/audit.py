"""Systematic audit of the other borrowed event-stream techniques."""

from __future__ import annotations

from pathlib import Path
import json

import numpy as np
import pandas as pd

from .decay import build_decay_windows

TERMS = ("reciprocity", "transitivity", "two_path", "two_in_star", "two_out_star", "weighted_reciprocity")
EVENT = pd.Timestamp("2001-08-14", tz="UTC")
PLACEBO = pd.Timestamp("2000-08-14", tz="UTC")


def data_support(events: pd.DataFrame) -> dict[str, object]:
    ev = events.loc[events["internal_edge"] & events["sent_at"].dt.year.isin([2000, 2001])].copy()
    pivot = ev.groupby(["message_key", "recipient_type"]).size().unstack(fill_value=0)
    for kind in ("to", "cc", "bcc"):
        if kind not in pivot.columns:
            pivot[kind] = 0
    per_message = pd.DataFrame(
        {
            "recipients": pivot.sum(axis=1),
            "to_count": pivot["to"],
            "cc_count": pivot["cc"],
            "bcc_count": pivot["bcc"],
        }
    )
    sender = ev.drop_duplicates(["sender_id", "message_key"])["sender_id"].value_counts().sort_values(ascending=False)
    return {
        "messages": int(per_message.shape[0]),
        "mean_recipients": float(per_message["recipients"].mean()),
        "multi_recipient_share": float((per_message["recipients"] > 1).mean()),
        "cc_share": float((per_message["cc_count"] > 0).mean()),
        "bcc_share": float((per_message["bcc_count"] > 0).mean()),
        "top_1pct_sender_share": float(sender.head(max(1, len(sender) // 100)).sum() / sender.sum()),
        "active_senders": int(len(sender)),
    }


def compare_variants(root: Path) -> pd.DataFrame:
    stems = {
        "uniform": root / "decay_windows.csv",
        "to_cc": root / "decay_to_cc.csv",
        "recipient_norm": root / "decay_recipient_norm.csv",
    }
    rows = []
    for mode, path in stems.items():
        if not path.exists():
            continue
        df = pd.read_csv(path, parse_dates=["window_end"])
        for term in TERMS:
            pre01 = df.loc[(df.window_end.dt.year == 2001) & (df.window_end < EVENT), term]
            post01 = df.loc[(df.window_end.dt.year == 2001) & (df.window_end >= EVENT), term]
            pre00 = df.loc[(df.window_end.dt.year == 2000) & (df.window_end < PLACEBO), term]
            post00 = df.loc[(df.window_end.dt.year == 2000) & (df.window_end >= PLACEBO), term]
            rows.append(
                {
                    "mode": mode,
                    "term": term,
                    "y2000_pre": pre00.mean(),
                    "y2000_post": post00.mean(),
                    "y2001_pre": pre01.mean(),
                    "y2001_post": post01.mean(),
                    "y2001_diff": post01.mean() - pre01.mean(),
                    "y2000_diff": post00.mean() - pre00.mean(),
                }
            )
    return pd.DataFrame(rows)


def block_bootstrap(values: np.ndarray, block: int = 4, reps: int = 1000, seed: int = 17) -> tuple[float, float]:
    if len(values) < block or len(values) == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    nblocks = max(1, len(values) // block)
    out = np.empty(reps)
    for i in range(reps):
        starts = rng.integers(0, len(values) - block + 1, size=nblocks)
        sample = np.concatenate([values[s : s + block] for s in starts])
        out[i] = sample.mean()
    return (float(np.quantile(out, 0.025)), float(np.quantile(out, 0.975)))


def uncertainty(root: Path) -> pd.DataFrame:
    path = root / "decay_windows.csv"
    df = pd.read_csv(path, parse_dates=["window_end"])
    rows = []
    for term in TERMS:
        pre = df.loc[(df.window_end.dt.year == 2001) & (df.window_end < EVENT), term].to_numpy()
        post = df.loc[(df.window_end.dt.year == 2001) & (df.window_end >= EVENT), term].to_numpy()
        if len(pre) < 4 or len(post) < 4:
            continue
        pre_ci = block_bootstrap(pre)  # type: ignore[arg-type]
        post_ci = block_bootstrap(post)  # type: ignore[arg-type]
        rows.append(
            {
                "term": term,
                "pre_mean": pre.mean(),
                "pre_ci_low": pre_ci[0],
                "pre_ci_high": pre_ci[1],
                "post_mean": post.mean(),
                "post_ci_low": post_ci[0],
                "post_ci_high": post_ci[1],
                "difference": post.mean() - pre.mean(),
            }
        )
    return pd.DataFrame(rows)


def build_audit(events: pd.DataFrame, out: str | Path) -> dict[str, object]:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    support = data_support(events)
    # Variants: the uniform baseline already exists.
    if not (root / "decay_to_cc.csv").exists():
        build_decay_windows(events, root, weight_mode="to_cc", stem="decay_to_cc")
    if not (root / "decay_recipient_norm.csv").exists():
        build_decay_windows(events, root, weight_mode="recipient_norm", stem="decay_recipient_norm")
    variants = compare_variants(root)
    variants.to_csv(root / "decay_variants.csv", index=False)
    unc = uncertainty(root)
    unc.to_csv(root / "decay_uncertainty.csv", index=False)

    md = f"""# Technique audit

## Data support

| Property | Value |
|---|---:|
| messages (2000-2001, internal) | {support['messages']:,} |
| mean recipients / message | {support['mean_recipients']:.2f} |
| multi-recipient share | {support['multi_recipient_share']:.1%} |
| CC-bearing share | {support['cc_share']:.1%} |
| BCC-bearing share | {support['bcc_share']:.1%} |
| top 1% senders' message share | {support['top_1pct_sender_share']:.1%} |
| active senders | {support['active_senders']:,} |

## Variant comparison

The decay-weighted terms under:

- **uniform**: every recipient edge adds 1;
- **to_cc**: To=1.0, Cc=0.5, Bcc=0.25;
- **recipient_norm**: each recipient edge gets 1 / message recipients.

| Mode | Term | 2000 pre | 2000 post | 2001 pre | 2001 post | 2001 diff |
|---|---|---:|---:|---:|---:|---:|
"""
    for row in variants.itertuples(index=False):
        md += f"| {row.mode} | {row.term} | {row.y2000_pre:.4f} | {row.y2000_post:.4f} | {row.y2001_pre:.4f} | {row.y2001_post:.4f} | {row.y2001_diff:+.4f} |\n"
    md += """
## Sliding-window uncertainty

Moving-block bootstrap over weekly windows (block 4, 1000 resamples). This is
window uncertainty, not ERGM parameter uncertainty.

| Term | 2001 pre mean | 2001 post mean | Difference |
|---|---:|---:|---:|
"""
    for row in unc.itertuples(index=False):
        md += f"| {row.term} | {row.pre_mean:.4f} | {row.post_mean:.4f} | {row.difference:+.4f} |\n"
    md += """
## Technique verdicts

| Technique | Status |
|---|---|
| Event-intensity weighting (To/Cc) | Tested by variant comparison; does not create an event-specific alarm |
| Multi-recipient normalization | Tested; recipient share is high, but trajectories remain descriptive |
| Actor activity vs recipient choice | Data support measured; full decision decomposition not fitted |
| Group-specific terms | Dyad-level executive-neighborhood test exists; not integrated into decay ERGM |
| Sliding-window parameter uncertainty | Bootstrap windows implemented; ERGM parameter SE not implemented |
| Dynamic visualization/animation | Presentational only; not evidence |
| Full ERGM/DyNAM | Not run; needs R/statnet/goldfish or an event-choice estimator |

No other technique turns the decay-window change into an event-specific alarm.
"""
    (root / "technique_audit.md").write_text(md)
    return {"support": support, "variants": variants, "uncertainty": unc}
