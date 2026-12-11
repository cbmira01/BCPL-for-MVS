# CBR.8 — Source Restoration and Native Compiler Construction

**CLOSED (qualified) by owner acceptance, 11 December 2026 EST.**
[Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)
remains open. CBR.9 — Reconstruction, Regression and Acceptance awaits its own owner opening.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 11 December 2026; owner acceptance recorded below

## Owner acceptance

On 11 December 2026 EST the owner wrote "Accept the closure." This record applies it to the [closure proposal](cbr8-closure-proposal-20261211.md) as written, with its twelve qualifications. The X46 source question (merging the helper into the repository interpreter) was asked in the same message as a question only; no decision on it is recorded.

## Accepted evidence

| MVS jobs | Accepted evidence |
| --- | --- |
| 3001 to 3019 | Round A: restored sources compile on seed and reduced images, with equal CODE and clean assemblies once input is trimmed. [Record](cbr8-round-a-plan-20261210.md) |
| 3020 to 3034 | D8 trailing-blank trim verified; three CBR.2 oracles amended. [Record](cbr8-d8-trailing-blanks-20261211.md) |
| 3039 to 3041 | Round B: 11 sections on both paths, identical lengths. [Record](cbr8-round-b-plan-20261211.md) |
| 3042, 3043 | Round C: job-private static link of both paths into a 19-section `CBRCOMP` module; not run. [Record](cbr8-round-c-plan-20261211.md) |
| 3044 to 3049 | Round D: interpreted error behavior, options, missing GET member, float literals. [Record](cbr8-round-d-plan-20261211.md) |

## Accepted decisions

D1 to D16 as recorded in the opening, design note, audit and round plans. No global number or X-class instruction was allocated in this march (X46 was allocated in CBR.6). Nothing was installed or promoted. Native execution and self-compilation remain unestablished.

## Qualifications and downstream obligations

Accepted as listed in the [closure proposal](cbr8-closure-proposal-20261211.md), section "Qualifications and downstream obligations", items 1 to 12: native `F`/ABORT behavior and the unrun native module; G!3/G!112 ownership not demonstrated; `$LOAD$` omitted (no overlays or load-and-go); map-level comparison only; the X46 helper held in a private interpreter patch (`ICINT20F`); D8 trim not installed and `TRIMINPUT` unimplemented; the shim's retirement from the resident build undecided; MAPSTORE wide counts permanent; option A without CODE comparison; the unchanged P/CP, 2^31 literal and cases 175 and 176 items; job-private candidates only. CBR.9 inherits these.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): drafted this record from the owner's acceptance.
