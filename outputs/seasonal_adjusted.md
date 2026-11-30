# Seasonally adjusted early warning

The weekly series is regressed on a linear trend, annual first/second Fourier
harmonics and a 2001 level shift, fitted only through the pre-event period. The
residuals are then compared for Jan–Aug 2000 and Jan–Aug 2001.

| Year | Metric | Residual variance | Diff variance | Lag-1 autocorrelation | Weeks |
|---|---:|---:|---:|---:|---:|
| 2000 | reciprocity | 0.000553 | 0.000899 | +0.069 | 33 |
| 2001 | reciprocity | 0.000130 | 0.000186 | +0.302 | 32 |
| 2000 | transitivity | 0.000357 | 0.000655 | +0.061 | 33 |
| 2001 | transitivity | 0.000191 | 0.000357 | +0.034 | 32 |
| 2000 | density | 0.000378 | 0.000486 | -0.321 | 33 |
| 2001 | density | 0.000032 | 0.000002 | +0.980 | 32 |
| 2000 | avg_degree | 0.122884 | 0.138325 | +0.372 | 33 |
| 2001 | avg_degree | 0.219555 | 0.279370 | +0.365 | 32 |
| 2000 | degree_centralization | 0.014341 | 0.025165 | -0.246 | 33 |
| 2001 | degree_centralization | 0.002501 | 0.002227 | +0.565 | 32 |

This is still exploratory: two annual cycles cannot identify a stable seasonal
model, and a linear-plus-Fourier form may not match the coverage trend. After
adjustment, 2001 residual variance is lower than 2000 for reciprocity and
transitivity, so the raw-variance alarm does not survive. The residual
autocorrelation is higher for reciprocity, but this is not enough for an alarm.
