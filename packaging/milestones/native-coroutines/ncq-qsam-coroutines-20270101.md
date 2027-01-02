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

## Round B results (owner-reported, JOBs 6037 to 6039, main 890402f5)

- **NCQB settled the comparison:** installed `EXT_ASM(BCPLQSAM)` equals the repository file (1083 records). Objects assembled from either differ from the installed `EXT_OBJ(BCPLQSAM)` in one record of 159, the END card, which carries the assembly date (`27.002` against `26.362`). The installed object links clean alone. So the installed source and object match the repository.
- **NCQC map (P0, no BCPLCO):** the unresolved `CO2INIT`, `CHANGECO` and `CO3DROP` belong to a linked `NCCOGLB` section (origin 39C0, length 70 hex) that the job never assembled or included. It appeared only when `&&PUQ`, the one-card dataset holding ` INCLUDE EXTLIB(BCPLQSAM)`, was in SYSLIN.
- **NCQA:** `NCQ1` compiled RC 0. `LK1` ended RC 4 with `NCCOGLBP` unresolved, a name only the NC.2 test job NCOE uses. `R1` was bypassed and `LS1` then ended the job (`IEF212I` data set not found): a step bypassed by COND is not tested by later COND, so `LS1` ran against a dataset that was never created.

## Hypothesis (not proven) and what this change does about it

The linkage editor may read past the single punched record of `&&PUQ` into stale storage or disk content left by an earlier job (the bridge object `NCCOGLB` from the job before; `NCCOGLBP` from an earlier NCOE run). BCPLCO would then only hide it by resolving the stray stubs, which would explain why cases 163 and 164 needed it. Job NCQC now tests this directly: the same link with `&&PUQ` and with the include card inline, each with and without BCPLCO, after assembling the bridge, and a listing of what `&&PUQ` holds. The four NCQA programs use the inline card, so they no longer depend on the answer.

Places using the one-card punched dataset (the same shape, so possibly affected; nothing is changed by this record): `tools/checks/run-nco-build` (NCOC, NCOP) and `tools/checks/run-nc1-trial`. The registered BCPLTIME and R.5 tests use `DECK` with `SYSGO DUMMY`, so their punched dataset holds the include card and the object deck; no documented JCL in `docs/product/` shows a punched dataset for `BCXSEL`. Whether the BCPLCO rule in the how-to is needed is decided only after NCQC.

## Deck faults found by reading the reports, and the offline check

Two rounds were lost to deck faults. `run-nco-qsam` now has `integrity()`: a step that names a passed dataset or load library must test the creating step and the steps it tests, unless the creator is unconditional. The passed datasets are now created by one unconditional IEFBR14 step, and the listing steps run with `COND=EVEN`.

## Round C results (owner-reported, JOBs 6049 to 6051, main e1f5625d) and the mechanism

- **NCQB:** unchanged (source equal, END-card date only).
- **NCQC settled the stale data:** P0 (punched `&&PUQ` linked, no BCPLCO) and P2 (`&&PUQ` with BCPLCO) left `NCCOGLB` and `NCCOROUT` unresolved; P1 (no `&&PUQ`), P3 and P4 (inline card) linked clean, so `BOOT(BCPLCO)` is not needed by `BCPLQSAM`. `&&PUQ` held an object deck (`BCPLSTB` naming `NCCOROUT` and `NCCOGLB`), which is the table step's object of an earlier job, not what the job punched.
- **Mechanism (assembler behavior, inferred from the evidence and from BCXPRE, which uses `PUNCH`):** with `PARM='OBJECT,NODECK'` the `PUNCH INCLUDE` card is in `SYSGO` (NCQA's link echoed the card twice, once inline and once from `&&OSQ`); `SYSPUNCH` is never opened, so `&&PUQ` has no end of file of its own and the linkage editor reads old disk content after it. Decks that use `OBJECT,DECK` (registered BCPLTIME and R.5 tests) do not share the fault. Affected: `run-nco-build` NCOC (fixed here: no `SYSPUNCH` dataset, no BCPLCO), NCOP and `run-nc1-trial` (diagnostic scripts, left as they are), and the wording of `docs/product/How-to-Use-System-Extensions.md` and `system-extensions/bcx/README.md` (clarified here). `system-extensions/bcpltime/README.md` point 3 is not affected; it punches `INCLUDE TIMEOBJ` for a deck link and names no SYSPUNCH dataset. No shipped JCL or installed member was changed.
- **NCQA:** all four programs compiled, linked and ran. The failures were faults in the test programs: `QSAMSVC` READ and WRITE require request word 3 to be zero and CLOSE requires words 1 to 3 to be zero (`bcplqsam.asm` `QCIOLKP`, `QCFIND`); the programs left them unset (NCQ1 FAIL 100, NCQ2 FAIL 23, NCQ3 FAIL 133). NCQ4's writes worked only because the stack word happened to be zero. Fixed: every request now sets words 2 and 3 (and 1 for CLOSE). NCQ4's listing ran into the JES separator pages; an end marker now closes the last segment. NCQ4 ended RC 8 with records `CO4-0`, `CO4-1`, as designed.
- **Round D (pending Cal's yes):** NCQA again (four combined programs) and NCOC (suite 026 cases 163 and 164, now linked without BCPLCO and without the punched dataset). The combined programs are not yet registered in suite 026; they are registered after they pass.

## Round D results (owner-reported, JOBs 6061 and 6070, main 720cfe80) and registration

- **NCQA (JOB 6061): PASS.** All four combined programs compiled, linked and ran; NCQ1 to NCQ3 printed their expected lines and wrote the expected records, NCQ4 ended RC 8 as designed with its two records flushed. So BCPLQSAM and coroutines work together in one CBRCOMP program in these cases: QSAM writes from the root and from two coroutines in turn, a reader coroutine, a worker deleted with its file open (closed by the finalizer at FINISH after the root kept writing), and STOP(8) inside a worker.
- **NCOC (JOB 6070): PASS.** Suite 026 cases 163 and 164 linked without BCPLCO and without the punched dataset, and printed their accepted lines. This confirms that BCPLQSAM alone needs no BCPLCO.
- **Registration.** The four programs are registered in suite 026 as test 0006 `nco-qsam-coroutines` (unit NCOF of `tools/checks/run-nco-build`, body and oracle in `tools/checks/run-nco-qsam`), unattended batch, highest job RC 8 allowed for that job only. Test 0003 `nco-qsam` now reads "without BOOT(BCPLCO)". Rehearsed offline only: deck build, `run-promoted-suite native-coroutines --check` and `--prepare-only`, and the registry judge against synthetic reports (correct and wrong R4 RC). The registered job NCOF had not yet run on MVS when this was written; its deck is the NCQA deck that passed (six extra lines of the registry path excepted). It ran in the suite 026 run recorded below.
- Scope not claimed: no READ-side interaction beyond NCQ2, no concurrent open handles across transfers beyond the cases above, and no installed object changed or reinstalled.

## Suite 026 run on MVS (owner-reported)

- **Main commit:** `27423adc`
- **Date and time:** 2027-01-02 03:37 UTC
- **Suite and command:** promoted suite `native-coroutines` (026), `tools/tests/run-promoted-suite native-coroutines --run`
- **Evidence folder:** `workarea/promoted-suites/native-coroutines/20270102T033736Z-4m8iiyd7`
- **Result:** 6 PASS, 0 FAIL: `nco-lifecycle`, `nco-contract`, `nco-qsam`, `nco-duplicate`, `nco-inspect`, `nco-qsam-coroutines`.
- **Jobs (extra, same date):** NCOA 6071, NCOB 6072, NCOC 6073, NCOD 6074, NCOE 6075, NCOF 6076. NCOD ended RC 16 and NCOF RC 8 (R4), both as expected.
- This is the first MVS run of the registered job NCOF (test 0006). The four combined programs passed with highest RC 8 allowed for that job only. Job numbers wrap after 10000, so they identify nothing without the commit, date and evidence folder above.

## Revision notes

- 2027-01-01 — Claude Code (Claude Sonnet 5.5): created.
- 2027-01-01 — Claude Code (Claude Sonnet 5.5): round A results and fixes.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): round B results, stale-data hypothesis, integrity check.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): round C results, mechanism, request-vector fixes, round D plan.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): round D results and suite 026 registration (test 0006).
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): suite 026 run result recorded; NCOF first run noted.
