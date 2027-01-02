# BCPLQSAM with native coroutines: source comparison and combined programs

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2027-01-01; owner request recorded below

**Status** — Follow-up of the closed Native Coroutines milestone (not a new milestone). Round A run by the owner 2027-01-01 (JOBs 6026, 6027; owner-reported) at main e483e6d2; fixes and round B prepared offline.

## Owner request

Cal, 2027-01-01 22:56Z: compare the BCPLQSAM source (the installed member against the repository) and make sure BCPLQSAM and coroutines play well together. The open question from NC.2 is in [nc2-round-results-20270101.md](nc2-round-results-20270101.md): the installed `BCPLQSAM` object makes `CO2INIT`, `CHANGECO` and `CO3DROP` unresolved when `BOOT(BCPLCO)` is not linked, although the repository source names none of them.

## Offline reading (agent; no MVS)

- `system-extensions/bcplqsam/bcplqsam.asm` has no `EXTRN`, no `V(...)` and no reference to the three names. Its only external contract is the `BCEX` descriptor with the finalizer `QSMFIN` and the dispatcher `QSMDISP` for `G!200`. Its history (`git log --follow`) never mentions them.
- Interaction points read from the source: the module keeps its own static save areas and state, and is non-reentrant and single-task; it saves registers at `12(R13)` of whatever R13 is current. `BCPLCO` copies the root's 16 registers into each worker's first context, so a worker runs with the root's R13 (the main MVS save area). `QSMDISP` saves R4 to R9 in the caller's BCPL workspace (R15), which on a worker is its own stack. A QSAM call is synchronous, so no coroutine transfer can happen inside one. The handle table is global, not per coroutine. By reading, the two should coexist; the programs below test it.
- NC.2 already passed `BCPLQSAM` cases 163 and 164 with `BOOT(BCPLCO)` in the link; no program yet used both in one run.

## Prepared for the bench (`tools/checks/run-ncq-round-a`, one Y)

`tools/checks/run-nco-qsam` builds two private jobs (nothing installed; installed datasets read with `DISP=SHR`):

| Job | What it shows |
| --- | --- |
| NCQB | Installed `EXT_ASM(BCPLQSAM)` against the repository file (text); both assembled with IFOX and compared with the installed `EXT_OBJ(BCPLQSAM)` and with each other (IEBCOMPR); installed object, both fresh objects, and installed object plus `BOOT(BCPLCO)` each link-edited alone (MAP, XREF) to show which carries the unresolved names. Findings go to `compare-findings.txt`. |
| NCQA | `tests/qsam/ncq1` to `ncq4` under `native-cambridge-compiler/coroutines/`: NCQ1 one output handle written by root and two coroutines; NCQ2 a reader coroutine that reads what NCQ1 wrote; NCQ3 worker opens and writes, is deleted with the file open, root keeps writing and ends with `FINISH`; NCQ4 `STOP(8)` inside a worker (run RC 8 by design). Each written dataset is listed by an independent IEBGENER step and compared with the expected records. |

Offline evidence (agent): `tools/checks/test_nco_qsam.py` (deck lint, oracles, verdicts, an end-to-end `--replay` through the real argument parser), with `test_nco_build` and `test_registry_plan`, and `tools/tests/check-registry`. The four BCPL programs were not compiled offline (no native compiler here): compile errors, if any, appear on the bench. Not yet registered in suite 026: that waits for a passing round and the owner's decision.

## Round A results (owner-reported, JOBs 6026 and 6027)

- **NCQB:** installed `EXT_OBJ(BCPLQSAM)` linked alone: RC 0, no unresolved names. Objects assembled from installed `EXT_ASM` and from the repository text are equal (IEBCOMPR RC 0) but both differ from the installed `EXT_OBJ` member (RC 8; records not yet examined). The text comparison was invalid (report slicing fault).
- **NCQA:** `CP1` (CBRCOMP, NCQ1) ended RC 8 and the job then ended with a JCL error (the run step used a referback to a bypassed link step), so no program ran. Cause found in the source: the program files carried their own `SECTION` card and the script adds one, giving two.
- **Fixes (this change):** `SECTION` cards removed from the four programs; run steps now name the module through `STEPLIB`, so a failed compile or link bypasses only its own program; compiler and link messages are printed on failure; segment markers added so NCQB slices correctly and prints the IEBCOMPR differences; new job NCQC repeats the NC.2 probe link with MAP and XREF to find what references `CO2INIT`, `CHANGECO` and `CO3DROP`. The earlier NC.2 conclusion is corrected in the NC.2 results record.

## Revision notes

- 2027-01-01 — Claude Code (Claude Sonnet 5.5): created.
- 2027-01-01 — Claude Code (Claude Sonnet 5.5): round A results and fixes.
