# Technique audit

## Data support

| Property | Value |
|---|---:|
| messages (2000-2001, internal) | 327,321 |
| mean recipients / message | 8.17 |
| multi-recipient share | 48.9% |
| CC-bearing share | 29.6% |
| BCC-bearing share | 0.0% |
| top 1% senders' message share | 48.9% |
| active senders | 6,042 |

## Variant comparison

The decay-weighted terms under:

- **uniform**: every recipient edge adds 1;
- **to_cc**: To=1.0, Cc=0.5, Bcc=0.25;
- **recipient_norm**: each recipient edge gets 1 / message recipients.

| Mode | Term | 2000 pre | 2000 post | 2001 pre | 2001 post | 2001 diff |
|---|---|---:|---:|---:|---:|---:|
| uniform | reciprocity | 0.1032 | 0.1177 | 0.1030 | 0.1356 | +0.0326 |
| uniform | transitivity | 0.0485 | 0.0576 | 0.0614 | 0.0710 | +0.0096 |
| uniform | two_path | 20987.2500 | 73068.7000 | 92765.0000 | 149864.3000 | +57099.3000 |
| uniform | two_in_star | 8643.5000 | 33217.6000 | 45588.9375 | 73918.2000 | +28329.2625 |
| uniform | two_out_star | 158125.7812 | 414437.1500 | 525883.9688 | 681632.4500 | +155748.4812 |
| uniform | weighted_reciprocity | 0.0892 | 0.0842 | 0.0707 | 0.0783 | +0.0076 |
| to_cc | reciprocity | 0.1032 | 0.1177 | 0.1030 | 0.1356 | +0.0326 |
| to_cc | transitivity | 0.0485 | 0.0576 | 0.0614 | 0.0710 | +0.0096 |
| to_cc | two_path | 20987.2500 | 73068.7000 | 92765.0000 | 149864.3000 | +57099.3000 |
| to_cc | two_in_star | 8643.5000 | 33217.6000 | 45588.9375 | 73918.2000 | +28329.2625 |
| to_cc | two_out_star | 158125.7812 | 414437.1500 | 525883.9688 | 681632.4500 | +155748.4812 |
| to_cc | weighted_reciprocity | 0.0857 | 0.0787 | 0.0674 | 0.0757 | +0.0083 |
| recipient_norm | reciprocity | 0.1032 | 0.1177 | 0.1030 | 0.1356 | +0.0326 |
| recipient_norm | transitivity | 0.0485 | 0.0576 | 0.0614 | 0.0710 | +0.0096 |
| recipient_norm | two_path | 20987.2500 | 73068.7000 | 92765.0000 | 149864.3000 | +57099.3000 |
| recipient_norm | two_in_star | 8643.5000 | 33217.6000 | 45588.9375 | 73918.2000 | +28329.2625 |
| recipient_norm | two_out_star | 158125.7812 | 414437.1500 | 525883.9688 | 681632.4500 | +155748.4812 |
| recipient_norm | weighted_reciprocity | 0.1708 | 0.2019 | 0.2058 | 0.2413 | +0.0356 |

## Sliding-window uncertainty

Moving-block bootstrap over weekly windows (block 4, 1000 resamples). This is
window uncertainty, not ERGM parameter uncertainty.

| Term | 2001 pre mean | 2001 post mean | Difference |
|---|---:|---:|---:|
| reciprocity | 0.1030 | 0.1356 | +0.0326 |
| transitivity | 0.0614 | 0.0710 | +0.0096 |
| two_path | 92765.0000 | 149864.3000 | +57099.3000 |
| two_in_star | 45588.9375 | 73918.2000 | +28329.2625 |
| two_out_star | 525883.9688 | 681632.4500 | +155748.4812 |
| weighted_reciprocity | 0.0707 | 0.0783 | +0.0076 |

## Technique verdicts

| Technique | Status |
|---|---|
| Event-intensity weighting (To/Cc) | Tested by variant comparison; does not create an event-specific alarm |
| Multi-recipient normalization | Tested; recipient share is high, but trajectories remain descriptive |
| Actor activity vs recipient choice | Data support measured; full decision decomposition not fitted |
| Group-specific terms | Dyad-level executive-neighborhood test exists; not integrated into decay ERGM |
| Sliding-window parameter uncertainty | Bootstrap windows implemented; ERGM parameter SE not implemented |
| Dynamic visualization/animation | Presentational only; not evidence |
| Full ERGM/DyNAM | Not run; needs R/statnet/goldfish or an event-choice estimator |

No other technique turns the decay-window change into an event-specific alarm.
