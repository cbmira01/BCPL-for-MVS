# Regression Test Registry — RTR.0 — Contract and inventory

**Status** — [CLOSED](rtr0-closure-20261214.md) by owner direction, 14 December 2026 EST
**Prepared by** — ChatGPT Codex (GPT-6), 14 December 2026. Owner direction recorded below.

## Authority and scope

The owner approved opening Regression Test Registry and RTR.0 on 14 December 2026. This settles D1 in the [milestone](milestone-regression-test-registry.md). Only RTR.0 was opened. The owner approved the contract and inventory recommendations. RTR.1 remains unopened.

Freeze the inventory at GitHub main `11754a8c6f34b0d298a829766b56a775647f97f7` (merge of PR #106). The workflow log records the merge of the proposal and the RTR.0 closure.

[Cambridge Compiler Bootstrap Restoration](../cambridge-compiler-bootstrap-restoration/milestone-formal-qualified-closure-20261213.md) remains CLOSED (qualified). RSTCOMP runs under ICINT20G. The 19-section CBRCOMP linked at RC 0. Native compiler execution remains unverified. NCC.0 waits for completion of RTR.2. NCC and BSL remain proposed.

## Opening inventory

Numbers below follow D3. Counts describe current coordinator selections. They include overlapping selections and carry no acceptance verdict.

| Suite number | Current selector | Selected | Legacy scope |
| --- | --- | ---: | --- |
| 001 | mr10 | 12 | Ordinary panel |
| 002 | mr10-coroutines-supported | 5 | Four shared probes and the valid-frame candidate |
| 003 | mr10-coroutines | 5 | Five original probes |
| 004 | mr10-probes | 11 | ACCEPTED manifest rows, including all five originals |
| 005 | bootstrap | 150 | 00–145 and 190–193 |
| 006 | runtime-extensions | 17 | 146–158 and 194–197 |
| 007 | bcpltime | 4 | 159–162 including both integration cases |
| 008 | bcplqsam | 17 | 163–176 and 198–200 |
| 009 | coroutines | 13 | 177–189 |
| 010 | coroutine-contract | 2 | co6-pair and co6-nested |
| 011 | icint20g | 9 | Installed interpreter |
| 012 | icint20-interp | 42 | Interpreter fixtures |
| 013 | native-float | 5 | Floating point |
| 014 | native-checking | 12 | Compiler options |
| 015 | native-compiler-build | 8 | Construction and link |
| 016 | native-runtime-candidate | 17 | Includes three nr-coroutine-* cases |

Sources reviewed at the freeze include the coordinator constants, MR10 panel, supported and development manifests, six tests/suites manifests, five promoted manifests and runner checks. Static inspection only. Preserve the [promoted evidence](../../operations/promoted-round-tests-20261214.md), including the replay of jobs 8826 and 8827.

## Contract

Use YAML with quoted three-digit suite and four-digit test numbers, names, family as an attribute and named gate sets. Assign each test one owner. Allocate new suites in plain order and tests from 0001 in ascending legacy order. Preserve permanent, unambiguous aliases. Use frozen manifest order for textual IDs after numeric cases.

Keep 160 and 161 at 007-0002 and 007-0003. Assign nr-coroutine-switch, nr-coroutine-overflow and nr-coroutine-probe to 009 while retaining their promoted execution unit. Check ownership separately from the baseline selector lists. For shared MR10 cases, retain named selectors as references to one owning row per test. Compare fixture, oracle and invocation before equating two selections.

For every row trace name, old identity, fixture, unit, adapter, engine, profile applicability, prerequisites, policy and reason, evidence path and verdict contract. A unit can judge multiple tests. Record every affected verdict and preserve existing job boundaries. Keep 083 SKIP, 175 and 176 device opt-in, punch authorization and registrar evidence routing for 194–197. Retain per-suite results and independent oracles. Preserve failure evidence and distinguish owner reports from offline checks.

## MR10 study and owner decisions

The [probe manifest](../../../mr10-kit-compiler/tests/dev-probes-manifest.tsv) marks 11 ACCEPTED and six UNVERIFIED. Historical acceptance and current outcome are separate. The [coroutine record](../../../mr10-kit-compiler/tests/10-coroutines/README.md) traces the original fixed-stack CODE=-1 to an invalid initial continuation frame. The valid-frame candidate has its own oracle. Keep the genuine diagnostic failure visible under D8.

Trace module linkage, named DDs, dynamic and many streams, multiple assignment, the five coroutine probes and vector allocation against their receipts. Examine echo, honors thesis, mapstore, Richards factorial compilation, v14 INTCODE and character translation individually. Check input decks, intended codes, oracle readiness and evidence before recommending disposition. Do not infer PASS from an expected code or silently enable unverified probes.

Owner accepted D5 dual display until owner retirement, D6 unchanged fixture paths, D7 retain and cross-check TSVs through parity with final disposition in RTR.4, and D9 unchanged evidence locations. The owner approved D8 as recorded in the study.

## Exit

The contract records the gate sets and complete mapping. D5–D9 are settled. Preserve an independent pre-change listing for parity. Registry implementation, coordinator changes and the separately authorized RTR.3 bench round belong to later marches. No JES, dataset, fixture, runner or historical evidence changes are authorized by this opening.

## Revision notes

- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner agreement on D5–D7, D9 and the RTR.0 approach. See the [contract and inventory](rtr0-contract.md) and [MR10 study](rtr0-mr10-study.md).
- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner approval of the remaining recommendations.
- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner closure of RTR.0.
