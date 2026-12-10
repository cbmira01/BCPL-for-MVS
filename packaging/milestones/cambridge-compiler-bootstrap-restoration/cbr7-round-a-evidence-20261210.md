# CBR.7 — Round A evidence and round B plan

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.7](cbr7-opening-20261210.md)

**Status** — Evidence record for round A (10 December 2026 EST). Round B is a plan only; it authorizes no job.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; results are owner-reported from the bench

## Method

One probe, `cambridge-compiler/tests/cbr7/counts.bcpl`, built under the C, K, P, CK and CP options through textual CODE (IFOX) and direct SYSGO, plus an uninstrumented direct-path reference (11 builds), linked against a job-private BCPLMAIN candidate (`tools/checks/cbr7_runtime.py`: real `CNTIMPL` and `STKCIMP`, overflow-safe `STKIMPL`) with a job-private CG370 candidate (`cbr7` profile in `tools/checks/cbr5-compiler.py`, the `#XAAAAAAAA` placeholder built at run time). The program prints the raw words at each procedure entry, read through the routine value. The expected counts follow from the source: START 1, LEAF 10, DEPTH 11, EVN 5, ODD 5. Runner: `tools/checks/run-cbr7-native`. Installed objects, the repository `bcplmain.asm`, defaults and registries were not changed.

## Job sequence (owner-reported)

| Job | Result |
| --- | --- |
| 2517 `CBR5CG`, 2518 `CBR7NAT` | Candidate build RC 0000. Compiles, assemblies and links RC 0000. Step RT1 (textual, option C) ended S0C4, PSW `078D2000 000A6226`, INTC 0010 (segment translation); later steps bypassed. No counting evidence. |
| 2519 `CBR5CG` | Passed. `CBR7NAT` refused before submission by the offline record-length check (73-column COND records, fixed in PR 22). |
| 2520 `CBR5CG`, 2521 `CBR7NAT` | Every step RC 0000, no abend. The first checker pass failed only on the agent's own expectations (BAL encoding and step list; fixed in PR 23). The saved job 2521 report was replayed offline: **PASS CBR7NAT JOB 2521: 11 builds checked, 0 problems**. |

## What job 2521 establishes

- All eleven builds ran to completion through both generation paths. The result word matched on every build, and no build abended.
- Raw inline counters read from the running programs equalled the source-derived values (START 1, LEAF 10, DEPTH 11, EVN 5, ODD 5) for K, P, CK and CP on both paths. K, P and CK were seen in the owner's first output; CP and the rest were confirmed by the replay (0 problems).
- Entry sequences: `BAL R14,20(R11)` encodes as `45EB0014` (K, P), `BAL R14,80(R11)` as `45EB0050` (CK, CP) and `BAL R14,60(R11)` as `45EB003C` (C): R11 sits in the index field, which is the encoding `MAPSTORE` matches. Counter words follow the BAL at entry word 2, and the frame word follows at entry word 3 (CK, CP) or 2 (C), with the layout confirmed by the printed words.
- Frame words are positive multiples of 4 and equal across the C and CK builds and both paths: START 60, LEAF 24, DEPTH, EVN and ODD 44 bytes (seen in the owner's output). The checker requires the frame words of the direct and textual builds to be equal, so the direct path's patched word (run-time sentinel overwritten by `GENSTKCK2`) agrees with the listing path's.
- Checked builds (C, CK, CP): the program printed its overflow marker, never reached the statement after the runaway recursion, and the step ended RC 0000 with no abend. This is consistent with the controlled overflow path; the checker does not test the `STACK OVERFLOW` message text itself (round B adds that).
- `MAPSTORE` reported START 1, LEAF 10, DEPTH 11, EVN 5, ODD 5 (the report-only check, last occurrence in the combined report), agreeing with the raw words.
- The combined entry `+80` runs for the first time: the earlier stub would have executed the frame word as an instruction.

## What it does not establish

- The cause of the first S0C4 (job 2518) is not proven. The runtime candidate was unchanged between jobs 2518 and 2521, and the C-option builds ran in 2521, so the unguarded read of routine values in the first probe is the likely cause; the probe was then made to guard its reads.
- Code-site counters (P and CP) are executed and `MAPSTORE` prints them, but their values are not compared with an independent oracle; only entry counts are.
- The `MAPSTORE` counts are not separated per build in the checker.
- Not yet tested: counter wrap, a frame word near 2^31 (the overflow-safe check), exact-at-limit and just-beyond-limit frames, coroutine workers (active limits), recursion through coroutine switches, malformed frame words, and a counted-and-rejected entry.
- Condition-code and program-mask preservation of `CNTIMPL` is exercised implicitly (P and CP execute sites) but not tested directly.
- Promotion, installation and the `/N` default are unchanged and untested.

## Round B plan (not authorized)

One consolidated bench job, direct path only (round A showed both paths identical), reusing the runner:

| Case | Build | Expected |
| --- | --- | --- |
| B1 counter wrap | K and CK | The program writes `#XFFFFFFFE` into the counter word of a procedure, calls it three times and reads back: 1 (wraps through 0, modulo 2^32). |
| B2 huge frame | C and CK | The program writes `#X7FFFFFF0` and `#X40000000` into the frame word of a procedure and calls it: controlled `STACK OVERFLOW` (the old signed add could pass). |
| B3 boundary | C and CK | The limit comes from `CHECKLIMIT()` (G!301) and the frame base from the argument address; frame words limit−W−4, limit−W and limit−W+4 are tried, one execution each. Accept up to the computed edge and reject beyond it; the edge must fall within 8 bytes of the prediction. This is characterization of the reconstructed boundary, not historical fact. |
| B4 malformed frame | CK | Zero and non-multiple-of-4 frame words end in the existing form-failure path. |
| B5 counted rejects | CK | Deferred: the program ends at a rejected entry, so no independent read of its counter exists. Recorded as a qualification unless a safe oracle is found. |
| B6 coroutines | CK, CP | Root plus two workers (`BCPLCO`, `COROUTIN` linked): counts per activation exact; worker overflow within its own limit is controlled; root limit restored after switches. |
| B7 per-build MAPSTORE | all | Separate the `MAPSTORE` section per build and compare it with the raw words. |
| B8 code sites | P, CP | Oracle for site counts from the textual listing: static site list per procedure and the loop-trip counts of the probe. |

B2 and B3 will also require the printed `STACK OVERFLOW` text. B5 and B8 may be deferred to a qualification if no safe, independent oracle is found. Unaligned counters and non-writable storage are not expected under these linkage attributes; the run records alignment from the printed addresses.

## Revision notes

None.
