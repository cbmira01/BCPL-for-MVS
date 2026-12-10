# CBR.7 — Checking and Counting: closure proposal (qualified)

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — Accepted by the owner on 10 December 2026 EST; see the [formal closure record](cbr7-formal-qualified-closure-20261210.md). Historical proposal text follows.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction and approval recorded separately

## Proposed outcome

CLOSED (qualified), on the scope below. The accepted scope is the job-private candidate runtime and CG370 candidate; nothing was installed or promoted.

## Evidence

| MVS jobs | Evidence |
| --- | --- |
| 2517–2521 | Round A: eleven builds (C, K, P, CK, CP; both generation paths; plus a plain direct build). Raw entry counts 1, 10, 11, 5, 5 equal the source-derived values; BAL encodings `45EB0014`, `45EB0050`, `45EB003C`; equal frame words across builds and paths; `MAPSTORE` agrees. Replay of job 2521: 0 problems. [Record](cbr7-round-a-evidence-20261210.md). |
| 2522–2525 | Round B: counter wrap modulo 2^32, huge and exact-limit frame words, malformed frame words, per-build `MAPSTORE`. Job 2525: 18 builds, 0 problems. [Record](cbr7-round-b-evidence-20261210.md). |

## Acceptance criteria (milestone CBR.7)

| Criterion | Status |
| --- | --- |
| C, K, P, CK, CP proven by native probes with independent expectations | Met for entry counts, entry sequences, frame words and overflow; code-site counts not independently checked (qualification 2). |
| Combined checking and counting enforces stack bounds and preserves entry invariants | Met: `+80` counts, then shares the checked-entry logic; huge, exact-limit and malformed frames behave as designed. |
| Historical `/CK` supported at the verified scope | Met for the candidate runtime and the scope above; the default stays `/N`. |
| Changing the default is separately approved | Not requested; not done. |
| Reporting through historical `MAPSTORE` | Met at ordinary counts; wide counts qualified (qualification 1). |

## Decisions applied

D1 (wrap modulo 2^32), D2 (count before the check), D3 (overflow-safe limit check) and D4 (run-time `#XAAAAAAAA` placeholder in the `cbr7` CG370 profile) were approved by the owner on 10 December 2026 and are implemented in the candidates. No global or X-class instruction was allocated.

## Qualifications and downstream obligations

1. **Wide counts in MAPSTORE.** A count of 8 or more digits, or a negative count, can overflow the 132-byte output record and stop the program with RC 12 (job 2523). The historical `MAPSTORE` and the unreliable `PRINTWIDTH` are unchanged. Candidate for CBR.8.
2. **Code-site counters (P, CP).** Executed and printed; not compared with an independent oracle.
3. **Coroutines.** Workers, active limits and counts per activation are not tested in this march.
4. **Rejected entries.** The counted-before-check behavior (D2) cannot be read back after the program ends.
5. **Candidates only.** The counting, `STKCIMP` and overflow-safe `STKIMPL` changes exist as a job-private patch (`tools/checks/cbr7_runtime.py`); the repository `bcplmain.asm` and the installed `BOOT_OBJ(BCPLMAIN)` still carry the stubs, so combined (`/CK`, `/CP`) output must not be run against the installed runtime. Adopting the change into the canonical source, the production build and the regression suite is an owner decision, planned for CBR.9. The `cbr7` CG370 profile is likewise not promoted.
6. **Reconstructed behavior.** Equality at the limit is accepted; the historical STKCK body is not recoverable. The wrap and overflow rules are the owner-approved reconstruction.
7. **Unexplained first abend.** Job 2518 ended S0C4 before the probe guarded its reads. The runtime was unchanged in the passing job 2521, so the unguarded read is the likely cause; it was not separately reproduced.
8. **Text path.** Round B used the direct path only.

## Owner decisions requested

1. Accept CBR.7 as CLOSED (qualified) on this scope, or amend it.
2. Whether to adopt the candidate runtime changes into `bootstrap-toolchain/asm/bcplmain.asm` now (separate PR, with the status and regression consequences) or leave them for CBR.9.
3. Opening CBR.8 is a separate decision.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): status line updated after the owner's acceptance.
