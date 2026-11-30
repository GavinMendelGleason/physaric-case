# Derivative alarm scan

No derivative rule produced an alarm with zero prior 2001 alarms and a final-window alarm.

Best candidate:

- Feature: `d7_cliques_per_edge` — 7-day change in active cliques per edge.
- Rule: prior 90-day 99.9th percentile, high tail.
- Prior 2001 alarm: **3 June 2001** (one prior alarm).
- Final alarm: **29 November 2001** (three days before the 2 December filing).
- 2001 total: 2 alarms.
- 2000 placebo: 4 alarms.

The same result holds for `slope7_cliques_per_edge` because it is the same change divided by seven.

This is materially better than the 18-alarm normalized-level rule, but it is still not a single clean alarm: one prior 2001 alarm and four 2000 alarms. It is a candidate for review, not a deployable detector.

The founder paper,

> Lukas Zenk and Christoph Stadtfeld, "Dynamic organizations. How to measure
> evolution and change in organizations by analyzing email communication
> networks," *Procedia - Social and Behavioral Sciences* 4 (2010) 14–25,
> doi:10.1016/j.sbspro.2010.07.479,

provides methodological lineage for treating email as an observable of
organizational change. It does not provide an alarm threshold, false-alarm
budget or prospective validation.
