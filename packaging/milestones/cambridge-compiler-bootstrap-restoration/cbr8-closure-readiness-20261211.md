# CBR.8 — Source Restoration and Native Compiler Construction: closure readiness

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — PROPOSAL. CBR.8 is OPEN. This record assesses closure readiness; it is not a closure proposal and requests no acceptance.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 11 December 2026; owner direction recorded in the project thread ("merged; proceed")

## Finding

Four of the five milestone acceptance elements are evidenced. One is not: **verified interpreter-hosted compiler error behavior including first-phase F**. The milestone also requires the compiler-dependent ABORT tests at CBR.8, and the opening record put READFLOAT restoration in scope. None of these has bench evidence. A closure on today's evidence would have to carry them as qualifications. I recommend one more bench round (round D) before proposing closure, so that the qualified closure, if any, does not carry an acceptance criterion as an open item.

## Acceptance elements against evidence

| Element | Status | Evidence |
| --- | --- | --- |
| Source provenance and demotion audit | Met | [Audit](cbr8-stage2-audit-20261210.md); D8 trailing-blank change and its record; rows 5, 10 and 11 reconciled in round A; row 3 retained with justification (D12) |
| Verified compiler error behavior including first-phase F | **Not evidenced** | No round has tested compiler diagnostics or `F` |
| Complete native compiler object inventory | Met | Round B (job 3041): 11 sections on both paths, identical lengths |
| IEWL map and static linkage, intended entry, no unresolved required symbols | Met, qualified | Round C (job 3043): both paths RC 0, 19 sections, entry 00 equal to the origin of `BCPL`, no `IEW0461`, length 18960 (hex). Not run (out of scope) |
| Both generation paths verified at component scope | Met | Rounds B and C (map level, D9; object bytes not compared) |
| Compiler-dependent ABORT tests (milestone CBR.4 acceptance) | **Not evidenced** | Needs compiler-level GET and missing-member diagnostics |

## Carried-in items

| Item | State |
| --- | --- |
| READFLOAT historical expressions in the compiler | Not done; the `FLTOP` helper stays the default |
| First-phase F; first-phase A (CODEA) | F not done; A not done |
| `$LOAD$` audit | Done (D12); overlays and load-and-go unavailable in the static build |
| `bootstrap-host.bcpl` retirement | The reduced image gets DATE, WRAPOUTPUT, FINDPARM, UNRDCH and SKIPREC from module 11 (candidate ICLIB) and passed rounds A to C without BOOTHOST; retiring the shim from the resident `CAMBCOMP` build is an install decision, not made |
| MAPSTORE wide-count limit | Decision never requested; remains open |
| `G!3` / `G!112` ownership by map and exports | Deferred; COMPBLIB has the same length as BLIB, so the map alone does not show it |
| Code-site (P, CP) oracle; literals at or above 2^31; cases 175, 176 | Unchanged: remain open or blocked |

## Proposed round D (needs owner approval before any work)

Scope, one consolidated bench round with a single operator script:

1. First-phase F: compile deliberately faulty sources with the restored compiler and check the diagnostics and option `F` behavior against independent expectations.
2. Compiler-dependent ABORT tests: missing GET member, missing header, and the `ABORT` / `STANDARDABORT` paths, with expected RC and message.
3. READFLOAT: compile the historical float-literal source forms (no `FLTOP` substitute) and compare, or record why not.
4. The `G!3` / `G!112` ownership check from the round C map and exports (offline, no job).
5. First-phase A (CODEA): assess only; report, do not extend scope.

Decisions requested: D15, round D scope as above; D16, MAPSTORE wide-count (my recommendation: leave the historical `MAPSTORE` unchanged and record it as a permanent qualification, since fixing it alters historical output behavior).

## Alternative

The owner may instead accept CBR.8 as CLOSED (qualified) now, with items 1 to 3 above carried to CBR.9 as named obligations. That is the owner's decision; it would make an acceptance element a qualification, and the closure record would say so.

## Not authorized and not done

Running the native compiler load module; installing or promoting any object; opening CBR.9.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): created.
