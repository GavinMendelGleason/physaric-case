# Seasonal placebo check

The 2000 calendar year has no Enron CEO transition, but it has the same
summer/autumn calendar. If 2001's graph changes were driven by season or
coverage rather than the event, 2000 should show a similar direction.

August is excluded from the pre/post windows because the event is on
14 August.

| Year | Metric | Jan-Jul | Sep-Dec | Post - pre | Jun-Aug | Sep-Nov | Autumn - summer |
|---|---|---:|---:|---:|---:|---:|---:|
| 2000 | density | 0.0018 | 0.0014 | -0.0004 | 0.0015 | 0.0014 | -0.0001 |
| 2000 | transitivity | 0.0562 | 0.0758 | +0.0196 | 0.0495 | 0.0683 | +0.0187 |
| 2000 | reciprocity | 0.1213 | 0.1419 | +0.0206 | 0.1177 | 0.1373 | +0.0196 |
| 2001 | density | 0.0014 | 0.0012 | -0.0002 | 0.0012 | 0.0010 | -0.0001 |
| 2001 | transitivity | 0.0747 | 0.0850 | +0.0103 | 0.0628 | 0.0764 | +0.0136 |
| 2001 | reciprocity | 0.1247 | 0.1713 | +0.0466 | 0.1044 | 0.1673 | +0.0629 |

## Difference-in-differences

For a metric,

`DiD = (post_2001 - pre_2001) - (post_2000 - pre_2000)`.

- **reciprocity**: +0.0260
- **transitivity**: -0.0093
- **density**: +0.0003

## Reading

The 2000 no-crisis year shows the same summer-to-autumn increase in
reciprocity and transitivity as 2001. The 2001 increase is larger, but with one
event year, one placebo year, and changing mailbox coverage, this is not a
defensible event-specific effect. Treat the before/after result as descriptive.
