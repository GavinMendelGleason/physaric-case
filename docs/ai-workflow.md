# AI workflow

## What was delegated

AI agents were used for:

- scaffolding the Python package and CLI;
- drafting the header allowlist and parser tests;
- drafting the network and topology metrics, risk checks and plots;
- drafting the Lean graph definitions, fixtures and invariant proofs;
- reviewing the code for content leakage and raw-identifier output;
- drafting the decision record, README and presentation outline.

The human-owned decisions were the data boundary, the header allowlist, the identity-resolution rule, the finding selection rule, the privacy posture and the final claim.

## Guardrails

1. **Header-only by construction.** The reader discards forbidden fields while reading and stops at the first blank line. A sentinel-body test asserts the body never enters the parsed record.
2. **No raw identifiers in outputs.** HMAC pseudonyms are used everywhere; the risk report scans for email-shaped strings.
3. **Deterministic.** Timing buckets, bins, pseudonyms and split dates are fixed. The keyed HMAC is stable across runs.
4. **Tests before claims.** Header leakage, identity merging, topology metrics and risk scans are covered by pytest; `lean/check.sh` cross-checks the Lean fixture against networkx.
5. **Human review of findings.** The finding is selected by a pre-declared rule and emitted with the full comparison table; it is not chosen by cherry-picking a narrative.
6. **No content to an external model.** No email body, subject, folder or attachment was sent to an AI system. This build used header definitions and synthetic fixtures only.

## What the agents got wrong, and how it was caught

- The first header reader retained the full header block, including `Subject`. The sentinel test forced the allowlist filter to move into the read loop.
- The first identity resolver merged too aggressively on single names. The rule was changed to require a multi-token name plus local-part token support within the same organisation root.
- The first finding was raw volume. It fell, but the decline began in June, before the August split; summer is a plausible confounder. The finding was replaced with a topology result selected by the same pre-declared rule. Volume is retained as a caveated comparison.
- The first topology graph included self-loops created when identity resolution merged two addresses of the same person; `nx.core_number` rejected the graph. Self-loops are now removed before every graph metric, while the messages remain in the edge table.
- The first Lean `edgeCount` counted both stored orientations, so the triangle fixture reported six edges. The test caught it; the definition now counts an undirected edge once.
- The first Lean package used `import Std`, which lacks `Finset`/`Fintype`. It now uses the same Nix `leanPackages` + mathlib + Lake-override setup as `../lean-llvm`.
- The first risk view compared a mitigated fingerprint on a different, suppressed cohort with the unmitigated all-person view. The report now labels the cohorts and compares monthly vs quarterly activity on the same retained cohort; the minimum k remains 1.
- The first finding framing implied causality. The output now says association, includes three alternative splits, and carries the p-value and CI.

## Reproducing

```bash
./run.sh
uv run pytest
```

The AI workflow is not a claim that the agents were correct. It is a claim that their output was constrained by tests, explicit rules and human review.

## Lean scope

`lean/` formalises finite simple undirected graphs, degree, total degree, average
degree, density, directed graphs, reciprocal arcs and reciprocity, with proofs
that degree is bounded, density is nonnegative and reciprocity is in `[0,1]`.
Transitivity, k-core, assortativity and community structure remain empirical
measures; the README says so rather than implying a full formalisation.
