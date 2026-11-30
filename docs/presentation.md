# 15-minute presentation

## 1. Framing — 1 minute

Argus reads communication metadata to show how organisations actually work. The case is a small version of that job: Enron, 2001, headers only, no content.

## 2. Data boundary — 2 minutes

- Reader stops at the first blank line.
- Allowlist: From/To/Cc/Bcc/Date/Message-ID and X- variants.
- Subject, folders, file names, MIME headers and body are discarded at read time.
- Sentinel-body test.
- Transient direct identifiers; HMAC output; no raw identifiers in `outputs/`.

## 3. Pipeline — 3 minutes

- ingest → identity resolution → pseudonymisation → edge table.
- Conservative identity rule: multi-token name + local-part support + same org root.
- Internal graph: `enron.com` and subdomains.
- Deduplicate by message key; remove self-edges; UTC; 2001.

## 4. Finding — 4 minutes

Show `outputs/finding.md` and `outputs/monthly_metrics.csv`.

- Primary metric is **reciprocity of internal ties**, not message volume.
- Pre/post 14 August event; event week excluded; split 20 August: 0.0833 → 0.1137, +36.5%, 95% CI [+0.0165, +0.0441], p=0.000735.
- Transitivity +25.8% (p=0.0246); density, average degree, k-core and Gini flat.
- September/October rise; June split not significant. Association, not causation.
- Volume fell 28.8% but is summer-confounded; it is a comparison, not the pitch.

## 5. Longer view — 2 minutes

Show `outputs/monthly_network_long.png`.

- 1999–2002 monthly internal network, not only 2001.
- 2000 provides a previous summer; 1999 is sparse and 2002 is partial.
- The 2001 decline is part of a longer growth-and-contraction pattern, not an isolated year.
- Event line is 14 August 2001.

## 6. Blinded detector — 2 minutes

Show `outputs/blinded.md` and `outputs/blinded_changepoints.png`.

- Fixed graph-only features, robust scaling, first differences, three-month window.
- No event date, label or threshold in scoring.
- Top five: Jun 2001, Sep 2001, Aug 2001, Jul 2000, Apr 2001.
- August ranks third; a no-crisis July 2000 is in the top five.
- Post-hoc, not a prospective predictor; deep forecasting is not defensible with this sample.

## 7. Controls — 2 minutes

Show `outputs/fixed_cohort.md`, `outputs/exposure_study.md`, `outputs/degree_null.md`.

- Fixed cohort: reciprocity +27.2% (p=0.009), transitivity +28.2% (p=0.013).
- 2000 exposed per-person messages +4.06 vs +0.11 unexposed; 2001 +0.09 vs -0.04.
- Degree-preserving null z is large in both periods; the structure is unusual, but not event-specific.
- Reading: coverage control survives; event-specific exposure does not.

## 8. Dyad-level early warning — 2 minutes

Show `outputs/dyad_study.md` and `outputs/dyad_event_study.png`.

- Inner = both endpoints had pre-event direct contact with Lay/Skilling.
- Track reciprocal dyads, turn-taking and response gaps.
- 2001 inner turn-taking rises after the event, but 2000 inner also moves.
- No pre-event break uniquely identifies 2001; this is the closest dyad-level test and it does not produce an alarm.

## 9. Hypothesis portfolio — 1 minute

Show `outputs/hypotheses.md` and the individual reports.

- H1 seasonal/coverage: not event-specific.
- H2 direct vs broadcast: both years direct share rises; no unique shift.
- H3 core/community: core Jaccard `.286` vs `.202` in 2000; community overlap `.157` vs `.171`; no event-specific turnover.
- H4 early warning: raw variance `3.3x`; after weekly trend/Fourier adjustment residual variance is lower in 2001 (`0.00013` vs `0.00055`); not supported.
- H5 reply threads: infeasible; only 69 `In-Reply-To` and 104 `References` headers in 517,401 files; subject threading is forbidden.

## 10. Topology evidence — 2 minutes

Show `outputs/topology_report.md`.

- Left: seasonal reciprocity/transitivity means; summer dip, post recovery.
- Right: pre/post relative changes; green means p<0.05 and CI excludes zero.
- Density, average degree, max k-core and degree Gini stay flat.
- June placebo is not significant; the August timing is not a clean experiment.

## 11. Small-world comparison — 2 minutes

Show `outputs/smallworld.md` and `outputs/smallworld.png`.

- Node counts 200–2,000; before/after induced subgraphs.
- Matched random, ring lattice and scale-free references.
- Observed graphs are more clustered than matched random, with comparable or shorter sampled paths.
- `sigma > 1` suggests small-world-like structure, but the comparison is exploratory: sampled BFS paths, sparse subgraphs, non-degree-preserving references.

## 12. Risk — 3 minutes

Show `outputs/risk_report.md`.

- No raw emails in output.
- k-anonymity on behavioural quasi-identifiers.
- Exact monthly activity is highly identifying.
- Mitigation: quarters, coarser bins, suppression, aggregation.
- Real customer data: aggregate-only or DP, DPIA, works council, ISO 27001.

## 13. Trade-offs and next steps — 1 minute

- Strict header-only costs resolution accuracy; deliberate.
- Conservative identity merging under-merges; safer.
- What I would change with real customer data.
- What I would do first at Physaric: formalise the flow model and graph vocabulary in Lean; keep Python as the empirical instrument.

## Likely questions

- Why not use content? The brief forbids it; direct identifiers are already sensitive enough.
- Why this finding? Reciprocity is the largest significant change under the pre-declared rule; the full topology table and seasonal split are emitted.
- Is it causal? No; observational weekly test.
- Can you re-identify? Yes, likely, from behaviour; the risk report shows it and recommends aggregation/DP.
- What would you do differently? Reviewed alias service, k-threshold/DP, connector provenance, DPIA.
- Why two topology graphs? One shows the seasonal path; the other shows the effect is relational, not just more mail.
