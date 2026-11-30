# Blind forward test of literature-backed alarm signals

## Literature candidates

- **Clique concentration.** Collingsworth and Menezes reported that Enron's
  active email cliques jumped from about 100 to nearly 800 around a month before
  the December 2001 collapse, and that messages concentrated inside cliques.
  Reported at CompleNet 2009; no validated prospective test found.
- **Inter- versus intra-community communication.** Moriano, Finke and Ahn
  (Scientific Reports, 2019) found that the difference between inter- and
  intra-community link ratios detects Enron events better than email volume.
  The signal may occur before or after the event and was evaluated with known
  event labels.

## Forward test

Weekly internal graphs, 1999-2001. Features:

- maximal cliques of size at least three;
- cliques per active node;
- triangles;
- inter-community share;
- intra-community share;
- inter-minus-intra gap.

The community partition is fixed from 1999-2000 only. At each week, the
feature is compared with the previous 52 weeks; the alarm is the empirical
one-sided p-value at or below 0.05. The event date is not used until the final
evaluation. The 2000 calendar is the placebo.

| Feature | 2000 alarms | 2001 alarms | Pre-event alarms |
|---|---:|---:|---:|
| max cliques >= 3 | 23 | 4 | 0 |
| cliques per node | 9 | 5 | 0 |
| triangles | 21 | 5 | 0 |
| inter-community share | 2 | 22 | 3 |
| intra-community share | 0 | 0 | 0 |
| inter-minus-intra gap | 2 | 22 | 3 |

Pre-event is 15 July-13 August 2001.

## Reading

The clique signal does not reproduce forward: it never alarms before the event,
and the raw clique count false-alarms 23 times in 2000. The inter-community
signal does alarm before the event, but it also alarms 19 other times in 2001,
so it has no useful specificity.

The literature-backed retrospective signals do not survive a label-free
walk-forward test on this corpus. There is still no defensible pre-event alarm.
