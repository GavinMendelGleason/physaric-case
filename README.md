# Enron communication-network case

Header-only analysis of the public Enron email corpus for the Physaric engineering case.

## One command

```bash
./run.sh
```

This downloads and extracts the corpus if needed, installs the Python environment with `uv`, and writes all outputs to `outputs/`.

```bash
# optional overrides
ENRON_DATA_DIR=/path/to/enron ./run.sh
ARGUS_OUT=/path/to/out ./run.sh
```

Tests:

```bash
uv run pytest
```

## What this does

1. **Header-only ingest.** Reads bytes until the first blank line. Subject, folders, filenames, MIME headers and bodies are discarded as they are encountered; they never enter the parser. The allowlist is in `src/argus_case/headers.py`.
2. **Identity resolution.** Conservative, deterministic merging of addresses that share a multi-token name and organisation root, with local-part token support. It does not merge single first names or external organisations.
3. **Pseudonymisation.** Stable HMAC-SHA256 identifiers for people and organisations, using a generated key at `data/private/pseudonym.key` (gitignored). No raw identifiers are written to outputs.
4. **Temporal network.** Monthly 2001 snapshots of the internal Enron graph, plus weekly snapshots for period comparison. Metrics: messages, active nodes, edges, density, average degree, largest-component share, degree centralisation, average clustering.
5. **One finding.** A pre/post mid-August 2001 comparison (Skilling resigned; Lay returned), with Mann–Whitney p-value and bootstrap confidence interval. It is an association, not a causal claim.
6. **Re-identification risk.** Direct-identifier scan, k-anonymity on behavioural quasi-identifiers, exact monthly activity linkage, and a mitigated view with coarse time, coarser bins, suppression and aggregation.

## Deliverables

- `outputs/finding.md` — one finding with metric, confidence interval, p-value and caveat
- `outputs/monthly_network.png` — monthly internal network for 2001
- `outputs/risk_report.md` — linkage and k-anonymity risk, plus a mitigated view
- `docs/presentation.pdf` — the 15-minute walkthrough
- `docs/decision-record.md` — bounded data decisions
- `docs/ai-workflow.md` — what AI was used for, and what it was not

## Outputs

| File | Meaning |
|---|---|
| `outputs/events.parquet` | Pseudonymised edge table |
| `outputs/monthly_metrics.csv` | Monthly 2001 network metrics |
| `outputs/weekly_metrics.csv` | Weekly 2001 network metrics |
| `outputs/external_share.csv` | Internal vs external edge share |
| `outputs/monthly_network.png` | Monthly network chart |
| `outputs/finding.md` | One finding with evidence, confidence, limits |
| `outputs/finding.json` | Machine-readable finding and comparisons |
| `outputs/comparisons.csv` | All pre/post comparisons |
| `outputs/risk_report.md` | Re-identification risk assessment |
| `outputs/summary.json` | Ingest and finding summary |

Raw identifiers and the HMAC key are not written to `outputs/`.

## Design decisions

See `docs/decision-record.md` for the detailed data boundary, identity resolution, pseudonymisation, graph construction, finding, risk, trade-offs and what would change with real customer data. The one-page submission version is `docs/decision-record.pdf`.

See `docs/ai-workflow.md` for the AI-assisted build workflow and its guardrails.

See `docs/presentation.pdf` for the 15-minute walkthrough.

## Limits

The Enron corpus is an incomplete archive of senior staff, not a census. Identity resolution is conservative and will leave some aliases unmerged. The finding is observational. Person-level releases should be aggregate-only or differentially private in a real deployment; the risk report explains why.
