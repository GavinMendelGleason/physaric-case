# Predictive-cut presentation — 8 slides

The main deck is deliberately reduced to attempts with a plausible reason to
predict the event. The full 17-slide deck is `presentation-full.pdf`; its notes
are `presentation-full.md`. Risk, coverage controls, topology and small-world
material are retained there and in the reports.

## 1. Title — 1 minute

Header-only Enron network; descriptive and predictive attempts, no content.

## 2. The signal starts before the event — 4 minutes

Show the seasonally adjusted residual slide.

- Monthly residuals after linear trend + annual Fourier, fit through July 2001.
- Messages, active nodes, ties and reciprocity are below trend before 14 August.
- Reciprocity recovers afterward; 2000 has a similar summer dip.
- The pre-event decline is not a unique event alarm.

## 3. Blinded detector — 3 minutes

- Fixed graph-only features, robust scaling, first differences, three-month window.
- No event date, threshold or regime count in scoring.
- Top five: June 2001, September 2001, August 2001, July 2000, April 2001.
- August ranks third; no-crisis July 2000 is in the top five.
- Post-hoc; not a prospective predictor.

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

## 6. Normalized active-clique signal — 2 minutes

Show `docs/slides/clique_normalized_signal.png`.

- Active clique = maximal complete subgraph of size at least three.
- Normalize: active cliques per 1,000 messages.
- Walk-forward threshold: prior 90-day 99th percentile.
- 29 November 2001: 127.9 vs 127.05, three days before the 2 December filing.
- 18 alarm days in 2001, 6 in 2000; q=0.995 misses.
- Candidate for human review, not a deployable alarm.

## 7. Method and limits — 2 minutes

- Daily internal graph; direct email is an edge.
- Maximal complete subgraphs of size ≥3.
- Normalize by messages; removes the 19 November volume spike.
- Prior 90-day threshold; no future data, no event date in the score.
- Margin 0.84; the signal is fragile and false-alarms about 1–2 times per month.
- Method lineage: Zenk & Stadtfeld (2010), dynamic email-network change.

## 8. Closing — 1 minute

- A pre-event decline.
- A failed event-specific predictor.
- One normalized candidate with a three-day lead, but fragile.
- Exact risk and control details in the full deck and reports.

## Likely questions

- Why only eight slides? These are the material predictive attempts; descriptive controls and risk are in the full deck.
- Why keep the title/closing? They frame the predictive question and verdict; they make no empirical claim.
- Is August third enough? No; June is higher and July 2000 is in the top five.
- Does the variance signal survive? No; seasonal adjustment reverses it.
