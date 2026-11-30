# Re-identification risk

## Result

The pseudonymised event table contains **0** email-shaped strings. It contains no raw email addresses by construction; this scan is a guard against accidental leakage.

| Check | Unmitigated | Mitigated |
|---|---:|---:|
| People | 86,956 | 10,711 |
| Equivalence classes | 799 | 219 |
| Minimum k | 1 | 1 |
| People in classes below k=5 | 486 (0.6%) | 107 (1.0%) |
| Largest class | 8,851 | 1,297 |
| Monthly activity fingerprint uniquely identifies | 18.8% | 84.1% |
| Quarterly activity fingerprint uniquely identifies | 11.7% | 74.8% |

The unmitigated column covers all 86,956 people. The mitigated column covers only the 10,711 people retained by the minimum-activity threshold, so its percentages are not a
population-wide comparison. Within that retained cohort, coarsening monthly activity to quarters
lowers the share whose activity vector is unique from 84.1% to 74.8%.

## Method

The quasi-identifiers are: message volume, degree, active months, internal-edge ratio, first active month and last active month. Bins are quantile-based. The unmitigated view uses monthly first/last activity; the mitigated view uses quarter-level first/last activity, coarser bins, suppresses people with fewer than 20 messages, and aggregates monthly activity to quarters.

## What this means

Even without names, communication behaviour is a fingerprint. The exact monthly activity vector is highly identifying; a customer-facing release should not publish person-level monthly activity at full resolution. Coarsening to quarters reduces activity-vector uniqueness in the retained cohort, but the minimum k is still 1; this is not a release guarantee. A real release needs a suppression/k-threshold policy and, for customer data, differential privacy or aggregation-only release.

## Tests an adversary could run

1. **Direct identifier scan** — search output for raw emails, names, domains and message IDs.
2. **Activity-vector linkage** — match a target's monthly message counts to the pseudonymised table.
3. **Quasi-identifier linkage** — match degree, volume, active period and internal/external ratio against public information.
4. **Graph-structure linkage** — use distinctive correspondent degree patterns or rare edge timestamps.

## Mitigations in this repo

- Headers only; Subject, folders, file names and bodies never parsed.
- Keyed HMAC pseudonyms; no reversible map is written.
- Person-level output contains pseudonymous IDs, not names, emails or raw domains.
- The risk report recommends quarter-level time, coarser bins, a minimum-activity threshold and aggregation before external release.

## Limits

This is a risk assessment, not a formal privacy proof. The Enron corpus is public and famous; any person-level release should be treated as re-identifiable under linkage. For real customer data, the release boundary should be aggregate-only or differentially private, with a DPIA and works-council review.
