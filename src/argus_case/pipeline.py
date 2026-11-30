"""End-to-end header-only Enron pipeline."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

import pandas as pd

from .analysis import build_finding
from .audit import build_audit
from .blinded import build_blinded
from .decay import build_decay_windows
from .dyad import build_dyad_study
from .hypotheses import core_community, directness_study, early_warning, write_hypothesis_results
from .ingest import ingest
from .network import (
    external_share,
    long_monthly_metrics,
    monthly_metrics,
    plot_long_monthly,
    plot_monthly,
    topology_report,
    weekly_metrics,
)
from .placebo import build_placebo
from .pseudonyms import Pseudonymizer, load_or_create_key
from .risk import build_risk_report
from .seasonal import seasonal_adjusted
from .smallworld import build_smallworld
from .study import degree_null, exposure_event_study, fixed_cohort


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maildir", required=True, help="Path to Enron maildir")
    parser.add_argument("--out", default="outputs", help="Output directory")
    parser.add_argument(
        "--key-file",
        default="data/private/pseudonym.key",
        help="HMAC key file. Generated on first run; keep it secret.",
    )
    parser.add_argument("--limit", type=int, default=None, help="Debug: cap files read")
    args = parser.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    key = load_or_create_key(args.key_file)
    pseudo = Pseudonymizer(key)

    print(f"Ingesting headers from {args.maildir}", file=sys.stderr)
    events, stats = ingest(args.maildir, pseudo, limit=args.limit)
    if events.empty:
        print("No events extracted", file=sys.stderr)
        return 2
    events.to_parquet(out / "events.parquet", index=False)

    print("Building monthly/weekly network views", file=sys.stderr)
    monthly = monthly_metrics(events)
    monthly_long = long_monthly_metrics(events)
    weekly = weekly_metrics(events)
    external = external_share(events)
    monthly.to_csv(out / "monthly_metrics.csv", index=False)
    monthly_long.to_csv(out / "monthly_metrics_long.csv", index=False)
    weekly.to_csv(out / "weekly_metrics.csv", index=False)
    external.to_csv(out / "external_share.csv", index=False)
    plot_monthly(monthly, out)
    plot_long_monthly(monthly_long, out)

    print("Writing seasonal placebo and blinded detector", file=sys.stderr)
    build_placebo(monthly_long, out)
    build_blinded(monthly_long, out)

    print("Writing fixed-cohort, exposure and degree-null controls", file=sys.stderr)
    fixed_cohort(events, out)
    exposure_event_study(events, out)
    degree_null(events, out)
    build_dyad_study(events, out)
    build_decay_windows(events, out)
    build_audit(events, out)

    print("Running hypothesis portfolio", file=sys.stderr)
    directness, _ = directness_study(events, out)
    core = core_community(events, out)
    early = early_warning(monthly_long, out)
    seasonal_adjusted(events, out)
    write_hypothesis_results(directness, core, early, out / "hypotheses.md")

    print("Writing topology report", file=sys.stderr)
    topology_report(weekly, monthly, events, out)

    print("Building small-world comparison", file=sys.stderr)
    build_smallworld(events, out)

    print("Writing finding", file=sys.stderr)
    finding = build_finding(weekly, monthly, out)

    print("Writing risk assessment", file=sys.stderr)
    build_risk_report(events, out / "risk_report.md")

    summary = {
        "ingest": asdict(stats),
        "finding": finding["primary"],
        "validity": finding.get("validity"),
        "event_specific": finding.get("event_specific"),
        "outputs": [
            "events.parquet",
            "monthly_metrics.csv",
            "monthly_metrics_long.csv",
            "placebo.csv",
            "placebo.md",
            "blinded_changepoints.csv",
            "blinded.md",
            "blinded_changepoints.png",
            "fixed_cohort.csv",
            "fixed_cohort.md",
            "exposure_event_study.csv",
            "exposure_event_study.png",
            "exposure_did.csv",
            "exposure_study.md",
            "degree_null.csv",
            "degree_null.md",
            "dyad_weekly.csv",
            "dyad_event_study.csv",
            "dyad_event_study.png",
            "dyad_did.csv",
            "dyad_pre_event.csv",
            "dyad_study.md",
            "decay_windows.csv",
            "decay_windows.md",
            "decay_windows.png",
            "decay_to_cc.csv",
            "decay_to_cc.md",
            "decay_to_cc.png",
            "decay_recipient_norm.csv",
            "decay_recipient_norm.md",
            "decay_recipient_norm.png",
            "decay_variants.csv",
            "decay_uncertainty.csv",
            "technique_audit.md",
            "directness_event_study.csv",
            "directness_event_study.png",
            "directness_did.csv",
            "directness.md",
            "core_community.csv",
            "core_community.md",
            "early_warning.csv",
            "early_warning.md",
            "hypotheses.md",
            "seasonal_adjusted.csv",
            "seasonal_adjusted.md",
            "seasonal_adjusted.png",
            "weekly_metrics.csv",
            "external_share.csv",
            "monthly_network.png",
            "monthly_network_long.png",
            "topology_report.md",
            "topology_comparisons.csv",
            "seasonal_topology.csv",
            "edge_turnover.csv",
            "smallworld.csv",
            "smallworld.png",
            "smallworld.md",
            "finding.md",
            "finding.json",
            "comparisons.csv",
            "risk_report.md",
        ],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary["finding"], indent=2))
    print(f"\nOutputs: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
