# Decision record

## Architecture

```text
maildir file
  -> header allowlist reader (stop at blank line; discard Subject/folders/MIME)
  -> allowlisted field parser (From/To/Cc/Bcc/Date/Message-ID)
  -> conservative identity resolver
  -> HMAC pseudonymiser
  -> pseudonymised edge table (Parquet)
  -> monthly/weekly graph metrics
  -> topology report (seasonal/split sensitivity)
  -> finding + risk report
```

The Lean package `lean/` mirrors the graph vocabulary and proves degree,
density, reciprocity and edge-count invariants for the same finite-graph model.
`lean/check.sh` evaluates the triangle fixture through Lean and compares it with
the Python networkx values.

One command: `./run.sh`.

## Data boundary

**Content never enters the system.** The reader stops at the first blank line and only keeps allowed header fields. `Subject`, `X-Folder`, `X-Origin`, `X-FileName`, `Content-Type`, MIME encoding headers and the body are discarded as they are read. A sentinel-body test in `tests/test_headers.py` proves the body is not read.

Direct identifiers still enter transiently for identity resolution and pseudonymisation: names, email addresses, message IDs. Executive addresses are also used transiently to mark exposure; the event table stores only booleans, never the addresses. Raw identifiers are not written to `outputs/`. The HMAC key is stored in `data/private/pseudonym.key`, outside outputs, mode 0600.

Trade-off: strict header-only parsing means no content-based entity resolution or topic analysis. That is deliberate: the brief forbids content.

## Identity resolution

Conservative and deterministic:

- canonical email is lower-cased and normalised;
- merge when a multi-token display name matches within the same organisation root, or when a same-organisation address' local-part contains that normalised name;
- do not merge single first names, common names, or addresses across external organisations.

This under-merges rather than over-merges. The cost is duplicate people; the benefit is avoiding false joins that would corrupt degree and centrality. With real customer data I would add a reviewed alias table and an explicit merge-confidence field.

## Pseudonymisation

HMAC-SHA256 with a random 256-bit key, 16 hex characters:

- person: `P_<hmac>`
- organisation: `O_<hmac>`
- message: `M_<hmac>`

Stable across runs with the same key; irreversible without it. No reversible mapping is persisted. Message IDs are hashed and used only for deduplication.

## Graph construction

- One edge per sender-recipient pair per message.
- Duplicate messages deduplicated by message key.
- Self-edges removed.
- Internal graph: both sender and recipient at `enron.com` or `*.enron.com`.
- External communication retained in the event table for share calculations, excluded from the internal graph.
- Dates normalised to UTC; 2001 analysis only.

## Finding

The primary claim is topological, not volume: internal-tie reciprocity rose from 0.0833 before the 14 August event to 0.1137 afterward (+36.5%), with a 95% bootstrap CI of [+0.0165, +0.0441] and Mann–Whitney p=0.000735. The event week is excluded; the first full post-event week starts 20 August. Transitivity rose +25.8% (p=0.0246); density, average degree, maximum k-core and degree Gini stayed roughly flat. The graph became more reciprocal and clustered, not merely larger.

Volume fell 28.8%, but summer is a plausible confounder. It is kept as a comparison and explicitly caveated in `finding.md` and `topology_report.md`, not used as the primary claim.

Monthly trend/Fourier residuals show messages, active nodes, ties and reciprocity below trend before 14 August; the decline begins before the event and 2000 has a similar summer dip. The 2000 no-crisis placebo shows the same summer-to-autumn increase in reciprocity (0.118 to 0.137, versus 0.104 to 0.167 in 2001); the simple DiD for reciprocity is +0.026, while transitivity's DiD is -0.009. A label-free change-point detector ranks August 2001 third behind June 2001 and September 2001. The dyad-level executive-neighborhood check also fails to produce a unique pre-event break; 2000 moves in the same direction. The raw early-warning variance signal also disappears after a weekly trend/Fourier seasonal adjustment. The finding is therefore descriptive, not event-specific or predictive.

The finding is selected by a deterministic rule (largest absolute percentage change among significant metrics), not by choosing a narrative after seeing the result. The full comparison table and three alternative split dates are emitted so a reader can audit the choice. The June split is not significant for reciprocity, so the event timing is not a clean natural experiment.

## Re-identification risk

The pseudonymised table is not automatically anonymous. The risk report measures:

- raw email-shaped strings in output;
- k-anonymity over behavioural quasi-identifiers;
- exact monthly activity-vector uniqueness;
- a mitigated view with quarter-level time, coarser bins, suppression and aggregation.

The conclusion is that person-level monthly behaviour is highly identifying. A real customer deployment should release aggregates or differentially private summaries, with a DPIA and works-council review.

## What I would change with real customer data

1. Replace the public-corpus identity heuristics with a reviewed identity/alias service and explicit confidence.
2. Carry the finite-graph definitions into the production pipeline: Lean proves the deterministic invariants, while stochastic assumptions remain testable hypotheses.
3. Add k-threshold suppression and differential privacy at the query layer, not just the report.
4. Add connector-level provenance, consent and retention controls.
5. Separate raw-zone, pseudonymised-zone and aggregate-zone access with audited jobs.
6. Add a proper DPIA, works-council review and ISO 27001 control mapping before any pilot data lands.
7. Validate the network model with the professor's stochastic assumptions; prove deterministic invariants, test stochastic ones.

## Trade-offs

- **Strict header-only** over content-rich resolution: safer, less accurate.
- **Conservative identity merging** over recall: fewer false merges, more duplicates.
- **Monthly/weekly graph** over message-level causal model: interpretable, not causal.
- **Topology over raw volume**: removes the most obvious summer confound, but the August split is still observational.
- **Lean for deterministic vocabulary and invariants** rather than for the empirical computation: the Python instrument stays auditable, the formal layer pins meanings.
- **HMAC pseudonyms** over tokenisation vault: no reversible mapping, simpler, but no legitimate re-identification path.
- **One command** over a distributed stack: reproducible on a laptop, slower on the full corpus.
