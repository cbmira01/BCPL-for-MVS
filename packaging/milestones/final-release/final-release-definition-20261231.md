# Final Release milestone — definition (not open)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: define this milestone and do not start it (31 December 2026 23:29Z)

**Status** — **DEFINED, NOT OPEN.** A definition only. Nothing here has run, no bench script exists, and no implementation is started. Opening the milestone, and each bench round in it, needs the owner's separate yes. Source read at `main` 22c50b1. Statements not checked against a source or a run are marked as **questions** or **[unverified]**.

## Goal

Publish a release without "rc" that carries every fix made since `0.2.0-rc1`, on its own tape, and prove that tape installs.

## Owner rules already recorded (restated, not changed)

- A final release without "rc" needs its **own tape, its own volume serial and its own install check**. Volume serials are independent of version numbers.
- The next free serial is **BC0008**. A failed tape run uses up its serial.
- **No tape until the owner says so.**
- Release tapes carry **only** the MR10 kit compiler and the native Cambridge compiler with its library. The bootstrap compiler is repository-only.
- Each bench round, deletion and publication needs the owner's separate yes; deletions are listed first.
- Rights: the recorded position stands (prerelease, rights stated as unresolved, no new grant). The owner handles that personally; this milestone adds nothing to it.

## Known content

- **Finding 4:** `packaging/distribution/docs/COMPILE.txt` still describes the old compiler path (`CAMBCOMP` under `ICINT19`) and says no tested compile JCL exists. It is a `DIST_DOCS` member of the `0.2.0-rc1` tape, so the published tape keeps the old text. It needs a rewrite against the current guides before the next tape.
- Other candidates, each depending on another milestone: the outcome of Native Coroutines (a library note or a fix), Front Door documentation, Owner Review findings sorted FIX NOW, and Historical Programs results if they are to ship (a **question**).

## Questions for the owner

| Q | Question |
| --- | --- |
| Q1 | **The version number.** Fixes only is a patch (for example `0.2.1`); new capability is a minor version (for example `0.3.0`). The recorded rule is: rc = retry of the same planned contents, patch = fixes only, minor = new capability, 1.0.0 = when the owner calls it stable (suggested after an untouched-TK5 tape install and settled rights). The content decides; the owner chooses. |
| Q2 | Does a final need the shelved Newcomer Trial first? Not assumed. |
| Q3 | Which of the listed milestones must close before the final? |

## Marches (proposed, following the shape of the Release milestone)

| March | Content | Needs |
| --- | --- | --- |
| FR.0 | Offline: decide the content list and version (Q1); fix `COMPILE.txt` and any other shipped text; draft the payload decisions. | Owner opens the milestone. |
| FR.1 | Offline: manifest, registry entry, guide and zip preparation. | Owner's decisions. |
| FR.2 | Bench: clean rebuild and the full regression, then the tape build with serial BC0008 in one uninterrupted run, and the recipient install check. | Owner's yes for each round and for the tape. |
| FR.3 | Publication and closure. | Owner's yes; owner's closure. |

## Rules (proposed)

| ID | Rule |
| --- | --- |
| R1 | Carry the standing release rules above without change. |
| R2 | The release contains only what has passed on the bench; shipped text is checked against the shipped objects. |
| R3 | No publication, tag or release without the owner's separate yes. |
| R4 | Results use PASS, FAIL, BLOCKED or NOT RUN; a rerun is not counted as an uninterrupted run. |

## Owner approval

None yet; the milestone is **not open**.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): definition written; milestone not open.
