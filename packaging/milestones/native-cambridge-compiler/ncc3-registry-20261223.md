# NCC.3 — Batch E registration proposal

Prepared by ChatGPT Codex (GPT-6), 23 December 2026 at 3e37a86c.
The [opening decisions](ncc3-opening-20261223.md) approve the three suite
destinations. The identity ranges, execution details and gate effects
below are proposed for owner review. No live registry changes yet.

| Proposed identities | Independent obligations |
| --- | --- |
| 014-0013–0014 | W1–W2 counter wrap |
| 014-0015–0018 | H1–H4 huge frames |
| 014-0019–0024 | B1–B6 below, equal and above limit |
| 014-0025–0030 | F1–F6 malformed frames |
| 018-0001–0005 | 4018, 4094, odd budget aligned to 4096, even 4096, 4202 |
| 018-0006–0008 | Truncated names and direct ESD structure, repeated EXTRN rejection, distinct control |
| 018-0009–0012 | Multiple sections and relocations, bridge entries and execution, declaration-only NEEDS, missing relocation target |
| 018-0013 | Both generated NAME cards and execution by member |
| 019-0001–0004 | NC3DEBUG, NC3FULL, NC1BOUND and NC3STATD |

Preserve 014-0001–0012 and their existing job. Append one verdict per
Round B case requiring both generation paths. Retain separate job and
step evidence. The native-checking runner currently fixes its ID list and
runs one deck. Extend it to run two additional jobs. The promoted-bench
selection includes native-checking, so it gains those jobs automatically.
Keep 018 native-section-contract and 019 core-runtime-diagnostics outside
that gate, selectable by suite under native-cambridge-compiler.
Keep the shared-vector case in 017-0005 and the candidate in 016-0014.

Use shared execution units for inseparable checks. Preserve each verdict
when evidence allows attribution. Missing path evidence cannot pass a
paired case. Retain expected negative RCs and exact diagnostics. Preserve
frozen RTR inventory and selection prefixes. Expected totals are 19 suites,
373 owners and 382 ordered references. Proposed Batch F runs 014, 018 and
019 explicitly (3 + 8 + 4 jobs) after offline parity and separate approval.

Evidence covers [limits](ncc3-size-20261223.md), [static linkage](ncc3-static-20261223.md),
[frame checks](ncc3-frames-20261223.md) and [DEBUGINT](ncc3-debugint-20261223.md).
