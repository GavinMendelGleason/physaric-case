# Enron communication-network case

Header-only analysis of the public Enron email corpus for the Physaric engineering case.

## Build

Prerequisites: Python 3.12, `uv`, and `git`. The first run downloads the
public Enron maildir unless `ENRON_DATA_DIR` points at an existing corpus.

### One command

```bash
./run.sh
```

`run.sh`:

1. downloads and extracts the Enron corpus if `data/enron/maildir` is absent;
2. installs the locked Python environment with `uv sync --frozen`;
3. runs the header-only pipeline into `outputs/` (or `ARGUS_OUT`);
4. builds `docs/presentation.pdf`, `docs/presentation-full.pdf`, and the
   `docs/slides/*.png` images from those outputs.

A clean checkout rebuild is therefore:

```bash
git clone https://github.com/GavinMendelGleason/physaric-case.git
cd physaric-case
./run.sh
```

To reuse an existing corpus instead of downloading:

```bash
ENRON_DATA_DIR=/path/to/enron ./run.sh
ARGUS_OUT=/path/to/out ENRON_DATA_DIR=/path/to/enron ./run.sh
```

The presentation build reads the same `ARGUS_OUT` as the pipeline.

### Generated artefacts

- `outputs/` — analysis tables, findings, risk report and plots.
- `docs/presentation.pdf` — 8-slide predictive cut.
- `docs/presentation-full.pdf` — 16-slide full deck.
- `docs/slides/*.png` — slide source images and chart images.
- `docs/decision-record.pdf` — checked-in one-page decision record.

`data/` and `outputs/` are gitignored; the generated PDFs and slide images are
committed so the submitted deck is inspectable from the repository.

### Tests

```bash
uv run pytest
```

Lean graph definitions and invariants, plus a Python cross-check:

```bash
./lean/check.sh
```

## What this does

1. **Header-only ingest.** Reads bytes until the first blank line. Subject, folders, filenames, MIME headers and bodies are discarded as they are encountered; they never enter the parser. The allowlist is in `src/argus_case/headers.py`.
2. **Identity resolution.** Conservative, deterministic merging of addresses that share a multi-token name and organisation root, with local-part token support. It does not merge single first names or external organisations.
3. **Pseudonymisation.** Stable HMAC-SHA256 identifiers for people and organisations, using a generated key at `data/private/pseudonym.key` (gitignored). No raw identifiers are written to outputs.
4. **Temporal network.** Monthly 2001 snapshots of the internal Enron graph, plus weekly snapshots for period comparison. Metrics include density, average degree, largest-component share, degree centralisation, clustering, reciprocity, transitivity, assortativity, maximum k-core and degree Gini.
5. **One finding.** Volume is seasonally confounded, so the primary finding is graph topology: internal-tie reciprocity rose after 14 August 2001. The volume comparison and the summer/autumn view are still emitted. It is an association, not a causal claim.
6. **Topology report.** Separate pre/post, seasonal and tie-turnover views, so a volume lull and a structural change are not conflated.
7. **Small-world comparison.** Node-count-scaled pre/post graphs against matched random, ring-lattice and scale-free references, with sampled BFS path lengths and a small-world sigma. Exploratory, not a classification.
8. **Seasonal placebo and blinded detector.** A no-crisis 2000 calendar gives the same summer-to-autumn direction; a label-free graph-only change-point score ranks August 2001 third, not first. The finding is descriptive, not event-specific.
9. **Coverage/exposure controls.** A fixed active-person cohort removes joiners/leavers; an executive-exposure event study compares exposed and unexposed people with a 2000 placebo; degree-preserving configuration nulls test reciprocity/transitivity against degree alone.
10. **Dyad-level early warning.** Tracks reciprocal dyads, turn-taking and response gaps inside the executive neighborhood, with a 2000 calendar placebo. It does not produce a unique pre-event alarm.
11. **Hypothesis portfolio.** Tests seasonal/coverage, direct-vs-broadcast, core/community stability and critical-slowing indicators. The raw early-warning variance is reversed after weekly trend/Fourier seasonal adjustment; reply-thread structure is not testable because the archive is sparse in `In-Reply-To`.
12. **Re-identification risk.** Direct-identifier scan, k-anonymity on behavioural quasi-identifiers, exact monthly activity linkage, and a mitigated view with coarse time, coarser bins, suppression and aggregation.
13. **Lean formalisation.** `lean/` defines the shared graph vocabulary and proves the basic invariants under the same Nix/Lake/mathlib pattern as `../lean-llvm`.

## Deliverables

- `outputs/finding.md` — one finding with metric, confidence interval, p-value and caveat
- `outputs/monthly_network.png` — monthly internal network for 2001
- `outputs/topology_report.md` — graph measures, seasonal view and tie turnover
- `outputs/smallworld.md` — node-count small-world comparison and caveats
- `outputs/smallworld.png` — clustering, path-length and sigma curves
- `outputs/risk_report.md` — linkage and k-anonymity risk, plus a mitigated view
- `docs/presentation.pdf` — predictive cut: eight slides with a plausible event-prediction rationale
- `docs/presentation-full.pdf` — full 16-slide walkthrough, including controls, risk and descriptive material
- `docs/decision-record.md` — bounded data decisions
- `docs/ai-workflow.md` — what AI was used for, and what it was not

## Outputs

| File | Meaning |
|---|---|
| `outputs/events.parquet` | Pseudonymised edge table |
| `outputs/monthly_metrics.csv` | Monthly 2001 network metrics |
| `outputs/weekly_metrics.csv` | Weekly 2001 network metrics |
| `outputs/external_share.csv` | Internal vs external edge share |
| `outputs/monthly_network.png` | Monthly 2001 network chart |
| `outputs/monthly_metrics_long.csv` | Monthly 1999-2002 metrics |
| `outputs/monthly_network_long.png` | Long-range monthly chart with coverage caveat |
| `outputs/placebo.csv` | 2000/2001 seasonal placebo and DiD calculations |
| `outputs/placebo.md` | Seasonal placebo/DiD reading |
| `outputs/blinded_changepoints.csv` | Label-free change-point scores |
| `outputs/blinded.md` | Blinded-style detector report and caveats |
| `outputs/blinded_changepoints.png` | Graph-only change-point score chart |
| `outputs/fixed_cohort.csv` | Pre/post metrics with a fixed active-person cohort |
| `outputs/fixed_cohort.md` | Fixed-cohort coverage control |
| `outputs/exposure_event_study.csv` | Weekly messages per person, exposed vs unexposed |
| `outputs/exposure_event_study.png` | 2000 placebo and 2001 exposure event-study plot |
| `outputs/exposure_did.csv` | Simple exposure pre/post differences |
| `outputs/exposure_study.md` | Exposure event-study caveats |
| `outputs/degree_null.csv` | Degree-preserving null comparisons |
| `outputs/degree_null.md` | Degree-null reading |
| `outputs/dyad_weekly.csv` | Weekly dyad reciprocity/turn-taking by executive exposure |
| `outputs/dyad_event_study.csv` | +/- 8-week dyad event study |
| `outputs/dyad_event_study.png` | Dyad-level early-warning plot |
| `outputs/dyad_did.csv` | Pre/post dyad differences |
| `outputs/dyad_pre_event.csv` | Pre-event dyad window vs 2000 |
| `outputs/dyad_study.md` | Dyad analysis caveats |
| `outputs/decay_windows.csv` | Two-week decay-weighted sliding-window structure terms |
| `outputs/decay_windows.md` | Decay-window method and caveats |
| `outputs/decay_windows.png` | Structural-term trajectories, 2000-2001 |
| `outputs/decay_variants.csv` | Uniform, To/Cc-weighted, recipient-normalized comparison |
| `outputs/decay_uncertainty.csv` | Moving-block bootstrap intervals |
| `outputs/technique_audit.md` | Systematic audit of the borrowed techniques |
| `outputs/directness_did.csv` | Direct/CC/broadcast before-after by year |
| `outputs/directness_event_study.png` | Directness event-study plot |
| `outputs/directness.md` | Directness hypothesis report |
| `outputs/core_community.csv` | Max-core and community stability checks |
| `outputs/core_community.md` | Core/community interpretation |
| `outputs/early_warning.csv` | Pre-event variance/autocorrelation by year |
| `outputs/early_warning.md` | Early-warning caveats |
| `outputs/hypotheses.md` | Hypothesis portfolio and verdicts |
| `outputs/seasonal_adjusted.csv` | Weekly trend/Fourier residual variance and autocorrelation |
| `outputs/seasonal_adjusted.md` | Seasonally adjusted early-warning reading |
| `outputs/seasonal_adjusted.png` | Reciprocity/transitivity residual series |
| `outputs/topology_report.md` | Graph measures, seasonal and split-sensitivity view |
| `outputs/topology_comparisons.csv` | Pre/post topology comparisons |
| `outputs/seasonal_topology.csv` | Pre-summer, summer, post and late means |
| `outputs/edge_turnover.csv` | Adjacent-week tie Jaccard and churn |
| `outputs/smallworld.csv` | Node-count scaled observed/random/lattice/scale-free comparison |
| `outputs/smallworld.png` | Clustering, path length and small-world sigma curves |
| `outputs/smallworld.md` | Method and caveats for the comparison |
| `outputs/finding.md` | One finding with evidence, confidence, limits |
| `outputs/finding.json` | Machine-readable finding and comparisons |
| `outputs/comparisons.csv` | All pre/post comparisons |
| `outputs/risk_report.md` | Re-identification risk assessment |
| `outputs/summary.json` | Ingest and finding summary |

Raw identifiers and the HMAC key are not written to `outputs/`.

## Design decisions

See `docs/decision-record.md` for the detailed data boundary, identity resolution, pseudonymisation, graph construction, finding, risk, trade-offs and what would change with real customer data. The one-page submission version is `docs/decision-record.pdf`.

See `docs/ai-workflow.md` for the AI-assisted build workflow and its guardrails.

See `docs/presentation.pdf` for the predictive cut, and `docs/presentation-full.pdf` for the full 16-slide walkthrough.

The Lean package is `lean/`; it uses the flake for Lean 4.35 and mathlib, and
`lake build` checks the definitions, triangle fixture and invariants.

## Limits

The Enron corpus is an incomplete archive of senior staff, not a census. Identity resolution is conservative and will leave some aliases unmerged. The finding is observational. Person-level releases should be aggregate-only or differentially private in a real deployment; the risk report explains why.
