# CBR.8 — Source Restoration and Native Compiler Construction: closure proposal (qualified)

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — PROPOSAL. CBR.8 is OPEN until the owner accepts or amends this proposal. Nothing here opens CBR.9.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 11 December 2026; owner direction recorded in the project thread ("proceed"); owner acceptance not yet given

## Proposed outcome

CLOSED (qualified), on the scope below: the interpreter-hosted restored compiler, native objects for its components on both generation paths, and a job-private static link of the native compiler load module that was not run. Nothing was installed or promoted.

## Evidence (owner-reported from the target; the agent's pastes were partly truncated and summarized by the coordinator)

| MVS jobs | Evidence |
| --- | --- |
| 3001 to 3019 | Round A: the undemoted bcpl, syn, trn and cg sources compile under the interpreted compiler, seed and reduced images, with equal CODE and clean IFOX00 assemblies once character input is trimmed (D8). Row 11 (`PK370`) removable. [Record](cbr8-round-a-plan-20261210.md) |
| 3020 to 3034 | D8 verification: `ICSKIP` 26, `ICSKEDGE` 27, `ICTRIM` 28, MEMBERCH, ICINT20 panel and FINDPARM pass; three CBR.2 oracles amended with approval. [Record](cbr8-d8-trailing-blanks-20261211.md) |
| 3039 to 3041 | Round B: 11 compiler sections on both paths with identical lengths; text path assembled one section at a time. [Record](cbr8-round-b-plan-20261211.md) |
| 3042, 3043 | Round C: both paths link into a job-private 19-section `CBRCOMP` module with COMPBLIB, no `$LOAD$`, RC 0, no unresolved symbols; entry 00 equals the origin of `BCPL`; not run. [Record](cbr8-round-c-plan-20261211.md) |
| 3044 to 3049 | Round D: interpreted error behavior, options `F`, `Q`, `R`, `A` and an unknown option, missing GET member, float literals through the FLTOP helper. Job 3049 PASS. [Record](cbr8-round-d-plan-20261211.md) |

## Acceptance criteria (milestone CBR.8)

| Criterion | Status |
| --- | --- |
| Source provenance and demotion audit | Met: [audit](cbr8-stage2-audit-20261210.md); rows 5, 10, 11 removed or reconciled; row 3 retained with justification; rows 7 and 8 explained (job 3002 for row 7) |
| Verified interpreter-hosted compiler error behavior including F | Met at the interpreted level (D15); native `F`/ABORT semantics not established (qualification 1) |
| Complete native compiler object inventory | Met at map level (D9): all 11 sections, both paths |
| IEWL map and static linkage, intended entry, no unresolved required symbols | Met, job-private; not run (qualifications 2 and 3) |
| Both generation paths verified at component scope | Met at map level; object bytes not compared (qualification 5) |
| Compiler-dependent ABORT tests (milestone CBR.4 acceptance) | Met for the compiler diagnostics (missing GET member, option and error paths) in the interpreted compiler; the native ABORT path is not run (qualification 1) |
| Native execution and self-compilation unestablished | Unchanged, as the milestone requires |

## Decisions applied

D1 (refined) and D2 to D7 (2026-12-10), D8 (trim, with the oracle amendments), D9 to D11 (round B), D12 to D14 (round C), D15 and D16 (round D) were approved by the owner and implemented. No global number or X-class instruction was allocated.

## Qualifications and downstream obligations

1. **Native F and ABORT.** Option `F` swaps G!3 for G!112; the interpreter has no abort concept and G!112 is a different routine there. Its real effect and the native ABORT path can be shown only by running the native compiler (excluded).
2. **Native module not run.** The `CBRCOMP` module was linked, never executed or kept. Entry convention at run time, `BCPLMAIN` start-up with this module and any behavior of the load module are unverified.
3. **G!3 / G!112 ownership.** COMPBLIB has the same section length as BLIB, so the map does not show that the master's `ABORT` stays distinct and COMPBLIB binds `STANDARDABORT`. Not demonstrated.
4. **`$LOAD$` omitted (D12).** Overlays and load-and-go are unavailable in the static native compiler.
5. **Map-level comparison only (D9).** Object bytes of the two paths were not compared. Round A assembled only the first section of multi-section CODE (IFOX00 stops at the first END); the CODE comparison covered all sections, and rounds B and C assembled per section.
6. **READFLOAT and X46.** The interpreted compiler reads float literals only through the CBR.6 FLTOP helper, which needs X46 in a patched interpreter (installed as `ICINT20F`) and the G!311 wrapper. X46 is not in the repository `icintv20.asm`; merging it is a separate source decision. The historical READFLOAT sequence is compiled natively in `LEX` (rounds B and C) but never run.
7. **D8 trim.** Trimming is the repository interpreter's default; the installed interpreter is unchanged. `TRIMINPUT` (G!20) is not implemented.
8. **Shim.** The reduced image gets DATE, WRAPOUTPUT, FINDPARM, UNRDCH and SKIPREC from module 11 and passed without BOOTHOST. Removing it from the resident `CAMBCOMP` build is an install decision, not made.
9. **MAPSTORE wide counts (D16).** A permanent qualification; the historical `MAPSTORE` is unchanged.
10. **Option A.** Accepted with its cross-compilation warning; CODE was not compared.
11. **Unchanged earlier items.** P/CP code-site oracle, literals at or above 2^31 (report-only), cases 175 and 176 blocked.
12. **Candidates only.** The `cbr8` and `cbr8float` images, the patched interpreter and the linked module are job-private.

## Owner decisions requested

1. Accept CBR.8 as CLOSED (qualified) on this scope, or amend it.
2. Whether to merge X46 into the repository interpreter (separate PR) or leave that for CBR.9.
3. Opening CBR.9 (reconstruction, regression and acceptance) is a separate decision.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): created.
