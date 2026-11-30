# Founder-style event-stream analysis

Applied the actor decisions described by Zenk & Stadtfeld (2010):

- **Rate**: how often does an actor send?
- **Choice**: to whom does the actor send?

The implementation uses `goldfish` DyNAM rate and choice models on the same
60-actor, 5,000-event sample used elsewhere. This is the founder method in the
event-stream modelling tradition, not an exact reimplementation of their
97-student merger simulation.

## Rate model

| Term | 2000 pre | 2000 post | 2001 pre | 2001 post |
|---|---:|---:|---:|---:|
| Intercept | -2.309 | -1.703 | -2.300 | -1.400 |
| In-degree | +0.059 | -0.021 | +0.033 | +0.018 |
| Out-degree | +0.228 | +0.189 | +0.127 | +0.170 |

The rate intercept rises after the split in both years: +0.606 in 2000 and
+0.900 in 2001. The event-year increase is larger, but this is a post-event
description, not a pre-event signal.

## Choice model

| Term | 2000 pre | 2000 post | 2001 pre | 2001 post |
|---|---:|---:|---:|---:|
| Inertia | 3.801 | 2.821 | 2.494 | 4.099 |
| Reciprocity | 0.896 | 0.660 | 0.533 | 0.460 |
| Transitivity | 0.247 | 0.237 | 0.192 | 0.181 |
| Same exposure | -0.023 | 0.288 | 0.124 | 0.036 |

The choice model reproduces the earlier event-specific inertia shift:
`+1.605` in 2001 versus `-0.980` in 2000. Reciprocity and transitivity fall in
both years.

## Verdict

The founder event-stream analysis is useful for measuring organizational change.
It is **not** an alarm: it estimates rate and choice after the period, and does
not produce a threshold, lead time or false-alarm rate. The applied model does
not alter the conclusion that no validated pre-event alarm exists in this
corpus.
