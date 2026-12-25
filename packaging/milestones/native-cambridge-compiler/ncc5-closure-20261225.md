# NCC.5 — Integration and acceptance: closure

**Status** — CLOSED (qualified) by owner direction on 24 December 2026 EST (25 December 03:24 UTC).
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction recorded below

## Owner direction

The owner asked whether to close NCC.5 as qualified, close the NCC milestone and then work on BSL. After the recommendation, the owner wrote
"OK: Close NCC5, close NCC milestone, and proceed BSL". This record applies the NCC.5 part to the [closure proposal](ncc5-closure-proposal-20261225.md)
as written, with its eleven qualifications. Acceptance is of CLOSED (qualified), not unconditional closure. The milestone closure is recorded
separately in the [milestone closure](milestone-closure-20261225.md). This record installs, promotes and releases nothing.

## What was accepted

The installed native Cambridge compiler (`CAMB_LOAD(CBRCOMP)`, JOB 697) builds its runtime library, compiles and runs the three fixture applications
on the text and direct paths, rebuilds itself from the maintained sources with eleven equal object comparisons, and after one controlled change in
a copy of the BCPL section produces the predicted changed message, with no ICINT20G or RSTCOMP step in the routine jobs (round B, JOBs 750, 752, 779
and 781). A clean rebuild from Git restores the compiler and its jobs (Guide Step 10; `NCCINST` JOB 894, `NCCRT` JOB 896). Permanent suite 021
`native-build-cycle` covers the cycle (PASS 4/4, JOBs 1898 to 1901). The closing regression passed as a combination of runs: production and promoted
011 to 016 at 8bcb0640, 017 to 020 at 955d7cd1, 021 at f9e00cc0, after the clean rebuild at e6bbb7b6. Details, run folders and the diff check between
the commits are in the [closure proposal](ncc5-closure-proposal-20261225.md) and the [closing gate record](ncc5-closing-gate-20261224.md); evidence in
`packaging/evidence/native-cambridge-compiler/bench/` (PR 140).

## Qualifications retained (accepted as CLOSED (qualified))

The eleven of the [closure proposal](ncc5-closure-proposal-20261225.md), unchanged:
1. The closing regression combines separate runs at separate commits; it is not one uninterrupted campaign, and some `tools/` changes altered test logic.
2. `mr10-coroutines` and `mr10-probes` were outside the selection; bootstrap 083 is a SKIP.
3. Suite 017 compares the frozen JOB 624 digests after replacing only the job date stamp and the assembler's END-record date.
4. The first suite 021 run failed on strict decoding of the report in the shared runner (fixed, PR 139).
5. MVS-only is shown for the build cycle, not for submission: every job was submitted through repository host tools.
6. The compiler descends from the digest-checked JOB 606 image through `NCCINST`, which every rebuild repeats; the seed image is the only compiler binary in Git; rights are unresolved.
7. Native `BLIB` was never compared with the interpreter-built `LIB`.
8. NCC.1 replay is lost by decision (hashed only).
9. NCC.4's nine qualifications are carried unchanged.
10. No release, tape, distribution, rights position or default-tool claim.
11. An empty `FETCH_HEAD` file in the owner's checkout root is unexplained.

## Not authorized

This closure does not authorize a release, a tape, an install, a promotion, a JES submission or a rights position. Opening any successor needs separate approval.

## Revision notes
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): initial record.
