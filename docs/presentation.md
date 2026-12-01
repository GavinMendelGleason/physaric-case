# Predictive-cut presentation — 8 slides

The main deck is deliberately reduced to attempts with a plausible reason to
predict the event. The full 16-slide deck is `presentation-full.pdf`; its notes
are `presentation-full.md`. Risk, coverage controls, topology and small-world
material are retained there and in the reports.

## 1. Title — 1 minute

Header-only Enron network; descriptive and predictive attempts, no content.

## 2. The rules — 2 minutes

- Content never enters: stop at the first blank line; body and subject are discarded.
- Allowlist only From/To/Cc/Bcc/Date/Message-ID and X- variants.
- Pseudonymise people and organisations; no raw identifiers in outputs.
- Build the network over time; give one finding with evidence and confidence.
- Assess re-identification risk and show mitigation.
- Deliver one-command repo, tests, decision record, AI workflow and deck.

## 3. The signal starts before the event — 4 minutes

Show the seasonally adjusted residual slide.

- Monthly residuals after linear trend + annual Fourier, fit through July 2001.
- Messages, active nodes, ties and reciprocity are below trend before 14 August.
- Reciprocity recovers afterward; 2000 has a similar summer dip.
- The pre-event decline is not a unique event alarm.

## 4. Dyad-level executive neighborhood — 3 minutes

- Inner = both endpoints were direct pre-event contacts of Lay/Skilling.
- Track reciprocal active dyads, turn-taking and response gaps.
- 2001 inner turn-taking rises after the event, but 2000 also moves.
- No pre-event break unique to 2001.

## 5. One candidate alarm: critical slowing — 3 minutes

Show `outputs/seasonal_adjusted.png`.

- Raw 2001 reciprocity variance `0.000468` vs 2000 `0.000140`; lag-1 `+0.535` vs `-0.565`.
- Weekly trend/Fourier residual variance is lower in 2001: `0.000130` vs `0.000553`.
- Residual lag-1 is higher (`+0.302` vs `+0.069`), but variance reverses.
- The raw variance signal does not survive adjustment; candidate only, not an alarm.

## 6. Method and limits — 2 minutes

- Daily internal graph; direct email is an edge.
- Maximal complete subgraphs of size ≥3.
- Normalize by edges; this controls for graph size.
- Rare variant: 7-day change in cliques per edge.
- Prior 90-day 99.9th-percentile threshold; no future data, no event date.
- 2001 alarms: 3 June and 29 November; 2000 placebo: four.
- One prior 2001 alarm; not zero.
- Method lineage: Zenk & Stadtfeld (2010), dynamic email-network change.

## 7. Rare derivative variant — 2 minutes

Show `docs/slides/clique_derivative_signal.png`.

- 7-day change in active cliques per edge.
- Prior 90-day 99.9th-percentile threshold.
- 2001 alarms: 3 June (prior) and 29 November (final).
- 2000 placebo: four alarms.
- Rare enough for review, but one prior 2001 alarm and four placebo alarms; not clean.

## 8. Closing — 1 minute

Enjoy the analysis.

Thank you,

Dr. Gavin Mendel-Gleason

## Likely questions

- Why only eight slides? These are the material predictive attempts; descriptive controls and risk are in the full deck.
- Why keep the title/closing? They frame the predictive question and verdict; they make no empirical claim.
- Does the variance signal survive? No; seasonal adjustment reverses it.
- Is one prior derivative alarm enough? No; there are four placebo alarms in 2000.
