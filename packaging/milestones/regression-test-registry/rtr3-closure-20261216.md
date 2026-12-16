# Regression Test Registry — RTR.3 — Bench parity round

**CLOSED without qualification** by owner direction on 16 December 2026 EST.

Prepared by ChatGPT Codex (GPT-6). The owner accepted parity under the
[milestone](milestone-regression-test-registry.md), [opening baseline](rtr3-opening-20261215.md)
and [bench procedure](rtr3-bench-20261215.md). The milestone remains open.

## Owner-reported MVS evidence

Both campaigns ran on Morkies at e0e611b440dde684f9c175f7692ffaa4b8e6f86b.
The ordinary phase recorded 19 MATCH results and RC 0 in
`mvs-state/rtr3/ordinary-scey5u0f`. The separately authorized device phase
recorded MATCH and RC 0 in `mvs-state/rtr3/devices-jeg9h6u2`.
The device coordinator summary is
`workarea/project-regressions/20261216T220535Z-12383-cwrh1t_o/summary.json`
and its elapsed time was 1m 01s. The agent reviewed the operator transcripts.
The local archives and raw JES reports remain on the owner's bench.

| Named selection | Observed results | RC |
| --- | --- | --- |
| 001 mr10 | 12 PASS | 0 |
| 002 mr10-coroutines-supported | 5 PASS including 002-0005 | 0 |
| 003 mr10-coroutines | 2 PASS, 003-0001 FAIL, 2 PASS | 1 |
| 004 mr10-probes | 7 PASS, 003-0001 FAIL, 3 NOT_RUN | 1 |
| 005 bootstrap | 149 PASS and SKIP 083 independently on default and explicit ICINT20G/RSTCOMP | 0 each |
| 006 runtime-extensions | 17 PASS including registrar receipts 194–197 | 0 |
| 007 bcpltime | 4 PASS including 160 and 161 | 0 |
| 008 bcplqsam | 15 PASS and 175/176 BLOCKED ordinarily. 17 PASS with authorized FB80 punch and FBA133 printer | 2 then 0 |
| 009 coroutines | 13 PASS | 0 |
| 010 coroutine-contract | 2 PASS | 0 |
| 011 icint20g | 9 PASS, one invocation shared across round C and promoted coverage | 0 |
| 012 icint20-interp | 42 PASS | 0 |
| 013 native-float | 5 PASS | 0 |
| 014 native-checking | 12 PASS | 0 |
| 015 native-compiler-build | 8 PASS in a fresh uninterrupted execution | 0 |
| 016 native-runtime-candidate | 17 PASS including three owned by 009 | 0 |

Both original fixed-stack runs retained the genuine interpreted CODE=-1 FAIL.
Only the named coroutine selection continued. The probes selection left
resumeco-chain, create-delete-static-pool and 11-getvec-freevec NOT_RUN in order.
The [MR10 disposition](rtr0-mr10-study.md) stands.

Numeric suite 004 separately passed all six owned probes, RC 0.
Selecting 009-0014 alone ran the complete run-cbr4-integration unit.
All eight passed, three owned by 009 and five by 016, RC 0.
Selections overlap. Acceptance is independent per invocation.

## Limits and next work

The [historical replay qualification](../../operations/promoted-round-tests-20261214.md)
for jobs 8826 and 8827 remains intact. CBRCOMP was never executed.
DR.5 coverage was reconciled across selections. No fresh uninterrupted DR.5
campaign is claimed. The [DEBUGINT comparison](rtr1-verification-20261214.md)
remains an independent maintenance obligation. No parity differences remain.

RTR.4 — Documentation and acceptance awaits owner approval. Decide D7 there.
Existing manifests remain in place. NCC.0 remains unopened.
