# 15-minute presentation

## 1. Framing — 1 minute

Argus reads communication metadata to show how organisations actually work. The case is a small version of that job: Enron, 2001, headers only, no content.

## 2. Data boundary — 2 minutes

- Reader stops at the first blank line.
- Allowlist: From/To/Cc/Bcc/Date/Message-ID and X- variants.
- Subject, folders, file names, MIME headers and body are discarded at read time.
- Sentinel-body test.
- Transient direct identifiers; HMAC output; no raw identifiers in `outputs/`.

## 3. Pipeline — 3 minutes

- ingest → identity resolution → pseudonymisation → edge table.
- Conservative identity rule: multi-token name + local-part support + same org root.
- Internal graph: `enron.com` and subdomains.
- Deduplicate by message key; remove self-edges; UTC; 2001.

## 4. Finding — 4 minutes

Show `outputs/finding.md` and `outputs/monthly_network.png`.

- Primary metric selected by the pre-declared rule.
- Pre/post 15 August 2001.
- Effect size, 95% bootstrap CI, Mann–Whitney p-value.
- Three alternative splits.
- Association, not causation.
- Corpus limits: senior-staff archive, missing messages, aliases, external recipients.

## 5. Risk — 3 minutes

Show `outputs/risk_report.md`.

- No raw emails in output.
- k-anonymity on behavioural quasi-identifiers.
- Exact monthly activity is highly identifying.
- Mitigation: quarters, coarser bins, suppression, aggregation.
- Real customer data: aggregate-only or DP, DPIA, works council, ISO 27001.

## 6. Trade-offs and next steps — 2 minutes

- Strict header-only costs resolution accuracy; deliberate.
- Conservative identity merging under-merges; safer.
- What I would change with real customer data.
- What I would do first at Physaric: formalise the flow model, extract a reference, ingest pilot data, test against the formalisation.

## Likely questions

- Why not use content? The brief forbids it; direct identifiers are already sensitive enough.
- Why this finding? It is the largest significant change under the pre-declared rule, with the full table emitted.
- Is it causal? No; observational weekly test.
- Can you re-identify? Yes, likely, from behaviour; the risk report shows it and recommends aggregation/DP.
- What would you do differently? Reviewed alias service, k-threshold/DP, connector provenance, DPIA.
