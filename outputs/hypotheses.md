# Hypothesis portfolio

| Hypothesis | Test | Verdict |
|---|---|---|
| H1: seasonal/coverage explains the graph change | 2000 placebo + fixed cohort | Not event-specific; fixed cohort survives but 2000 moves in same direction |
| H2: crisis shifts from broadcast to direct mail | direct/CC share, +/- 8 weeks | Not unique: direct share +0.034 in 2001 vs +0.005 in 2000; CC falls in both |
| H3: the same core/community persists while closing | max-core Jaccard, community overlap | Core composition changed: Jaccard 0.286; community overlap 0.157 |
| H4: critical slowing before the event | pre-event variance/autocorrelation vs 2000 | Candidate only: reciprocity variance 3.3x; lag-1 +0.54 vs -0.57, seven points |
| H5: reply-thread structure explains the change | In-Reply-To/References | Not tested: sparse/absent in the current header allowlist and archive |

The portfolio is deliberately small. Treat all p-values and plots as
descriptive until a pre-registered detector is evaluated on multiple events.
