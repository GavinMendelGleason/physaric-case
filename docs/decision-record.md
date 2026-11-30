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
  -> finding + risk report
```

One command: `./run.sh`.

## Data boundary

**Content never enters the system.** The reader stops at the first blank line and only keeps allowed header fields. `Subject`, `X-Folder`, `X-Origin`, `X-FileName`, `Content-Type`, MIME encoding headers and the body are discarded as they are read. A sentinel-body test in `tests/test_headers.py` proves the body is not read.

Direct identifiers still enter transiently for identity resolution and pseudonymisation: names, email addresses, message IDs. They are not written to `outputs/`. The HMAC key is stored in `data/private/pseudonym.key`, outside outputs, mode 0600.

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

Pre/post 15 August 2001 (Skilling resigned; Lay returned). The pipeline computes all network metrics, selects the largest significant change, and reports the effect size, bootstrap CI, Mann–Whitney p-value and three alternative split dates. It explicitly labels the result as observational.

The finding is selected by a deterministic rule (largest absolute percentage change among significant metrics), not by choosing a narrative after seeing the result. The full comparison table is emitted so a reader can audit the choice.

## Re-identification risk

The pseudonymised table is not automatically anonymous. The risk report measures:

- raw email-shaped strings in output;
- k-anonymity over behavioural quasi-identifiers;
- exact monthly activity-vector uniqueness;
- a mitigated view with quarter-level time, coarser bins, suppression and aggregation.

The conclusion is that person-level monthly behaviour is highly identifying. A real customer deployment should release aggregates or differentially private summaries, with a DPIA and works-council review.

## What I would change with real customer data

1. Replace the public-corpus identity heuristics with a reviewed identity/alias service and explicit confidence.
2. Add k-threshold suppression and differential privacy at the query layer, not just the report.
3. Add connector-level provenance, consent and retention controls.
4. Separate raw-zone, pseudonymised-zone and aggregate-zone access with audited jobs.
5. Add a proper DPIA, works-council review and ISO 27001 control mapping before any pilot data lands.
6. Validate the network model with the professor's stochastic assumptions; prove deterministic invariants, test stochastic ones.

## Trade-offs

- **Strict header-only** over content-rich resolution: safer, less accurate.
- **Conservative identity merging** over recall: fewer false merges, more duplicates.
- **Monthly/weekly graph** over message-level causal model: interpretable, not causal.
- **HMAC pseudonyms** over tokenisation vault: no reversible mapping, simpler, but no legitimate re-identification path.
- **One command** over a distributed stack: reproducible on a laptop, slower on the full corpus.
