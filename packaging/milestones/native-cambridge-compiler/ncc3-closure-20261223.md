# NCC.3 — Carried checks and qualifications

**Status** — CLOSED (qualified) by owner direction on 23 December 2026 EST.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-23 EST.

The owner directed closure after the [Batch G review](ncc3-registry-20261223.md)
at `0bdf9ac28ecc346372840af1ded751a134297f8b`. The [Native Cambridge Compiler milestone](milestone-native-cambridge-compiler.md)
remains OPEN. NCC.4 — Self-compilation fixed point remains unopened.

## Permanent regression acceptance

The operator ran the three affected suites at main
`8f9f686965ceb063656ca8516ed082208ea9fac8`. All 47 identities passed
in 4m 41s with RC=0, zero failures, skips or blocks. The [registration record](ncc3-registry-20261223.md)
lists all 15 receipts and private evidence locations. The panel included
12 existing and 35 new identities. The registry now has 19 suites,
373 owners and 382 ordered references. All 54 registry and 15 NCC.3
offline tests passed.

| Suite | JOBs | PASS | Disposition |
| --- | --- | ---: | --- |
| 014 native-checking | 676–678 | 30 | Promote all 18 run-cbr7-round-b cases with both direct SYSGO and IFOX00 required per case. |
| 018 native-section-contract | 679–686 | 13 | Promote distinct run-cbr5-limits and run-cbr5-static obligations. |
| 019 core-runtime-diagnostics | 687–690 | 4 | Accept DEBUGINT output, buffer behavior, bindings and private status. |

Retain the historical runners. Retire duplicate shared-vector execution
under a second owner. Keep 017-0005 and the historical candidate
016-0014 distinct. The [frame checks](ncc3-frames-20261223.md) exercise
wrap, huge, boundary and malformed words against the maintained Core Runtime.

The [size and dependency checks](ncc3-size-20261223.md) supersede the
[opening](ncc3-opening-20261223.md) prediction. The compiler accepted 4094
words. Both boundary budgets produced 4096 after alignment and correctly
triggered error 317, as did 4202. No 4095-word execution is claimed.
Repeated EXTRNs retain the expected IFO196 diagnostic. The
[static checks](ncc3-static-20261223.md) cover bridge entries, multiple
sections, member names and expected IEW0461 warnings.

[Target evidence](ncc3-debugint-20261223.md) establishes SYN FORMTREE at
G!150 and DEBUGINT at G!310 without reassignment. Signed output appends
to primary while alternate selection and caller state survive. Private
status is 0 through exact fit and 12 on insufficient room or a full
buffer. No BCPL expression result is specified. The December 16 offline
verifier repair remains separate from MVS acceptance.

## Qualifications retained

Apply the [opening ledger](ncc3-opening-20261223.md) and Batch G review
without revising historical CBR.9 evidence. Rows 1 and 2 are resolved
for controlled native execution. Automatic ABEND dispatch remains unverified.
Rows 4 and 10 retain NCC.2 acceptance. Rows 5, 7, 13 and 15 stay closed.
Retain 3 (static omission of $LOAD$), 6 (TRIMINPUT only), 8 (wide MAPSTORE),
9 (option A without CODE comparison), 11 (report-only large literals),
12 (PUTFW sentinel), 14 (expected MR10 probe failure) and 16 (BLIB provenance).

Preserve the [NCC.2](ncc2-closure-20261223.md) CODE exceptions at NC2FLOAT
122, LEX 2066 and CGD 2005. Reconstructed equality semantics, rejected-entry
count visibility, coroutine checking/counting and historical JOB 2518 remain
qualified. Compiler convergence belongs to NCC.4.
