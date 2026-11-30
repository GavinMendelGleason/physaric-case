# Hypothesis portfolio

| Hypothesis | Test | Verdict |
|---|---|---|
| H1: seasonal/coverage explains the graph change | 2000 placebo + fixed cohort | Not event-specific; fixed cohort survives but 2000 moves in same direction |
| H2: crisis shifts from broadcast to direct mail | direct/CC share, +/- 8 weeks | Not unique: direct share +0.034 in 2001 vs +0.005 in 2000; CC falls in both |
| H3: the same core/community persists while closing | max-core Jaccard, community overlap | Not event-specific: 2001 core Jaccard 0.286 vs 2000 0.202; community overlap 0.157 vs 0.171 |
| H4: critical slowing before the event | pre-event variance/autocorrelation vs 2000 | Raw variance 3.3x, but after weekly trend/Fourier adjustment residual variance is lower (0.00013 vs 0.00055); not supported |
| H5: reply-thread structure explains the change | In-Reply-To/References | Infeasible: only 69 In-Reply-To and 104 References headers in 517,401 files; subject threading is forbidden |

The portfolio is deliberately small. Treat all p-values and plots as
descriptive until a pre-registered detector is evaluated on multiple events.
