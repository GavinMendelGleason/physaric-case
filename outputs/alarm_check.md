# Alarm-model check

An alarm must be trained on information available before the alarm time, calibrated
without the event, and evaluated on a held-out stream. The event date is used only
after scores are produced.

## Fixed pre-event DyNAM score

The 2001 model was fitted on Jan 1-Aug 13 only and then frozen. Its coefficients
were used to score the 2001 post-event stream with `fixedParameters`; no
coefficient was re-estimated on post-event events.

| Period | Mean event log score | Events |
|---|---:|---:|
| 2000 post, 2000 pre-model | -2.914 | 5,000 |
| 2001 post, 2001 pre-model | -2.580 | 5,000 |

The pre-event model predicts 2001 post events **better** than the 2000 placebo.
A likelihood-drop alarm therefore does not fire. This is the opposite of the
post-event inertia result: the aggregate event choice became more predictable,
not less.

## Weekly pre-event anomaly detector

A robust Mahalanobis detector was fitted on 1999-2000 weekly internal-message
features: messages, active nodes, edges, density, average degree and reciprocity.
The threshold was the 99th percentile of 2000 scores. The 1999-2000 fit produced
one alarm in 2000; 2001 produced 23 alarms, including May and June, not only the
event week.

That detector has no useful event specificity.

## Verdict

There is no defensible pre-event alarm model from this corpus. The only
event-specific result currently supported is the **post-event** shift toward
existing ties. An alarm that fires on 14 August can be produced only
retrospectively, by choosing the threshold or feature after seeing the event.

The post-event inertia shift is **forensic, not preventive**. It describes how
the network reorganized after the shock; it cannot be used to avoid the shock.
Any alarm line must exclude it and use only information available before the
alarm time.

A real pre-event alarm needs multiple labeled events, leading indicators from
outside email headers (HR, legal, security, calendar), or a prospectively
registered detector evaluated on a held-out period.
