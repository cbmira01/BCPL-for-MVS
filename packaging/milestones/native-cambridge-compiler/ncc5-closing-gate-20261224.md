# NCC.5 — closing gate, first attempt (D6)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-24; owner direction and the separate Y answers are recorded in the owner's transcript below

**Status** — Gate **passed as a combination of runs** (25 December 2026); see the [closure proposal](ncc5-closure-proposal-20261225.md). Results are owner-reported from `tools/checks/run-ncc5-closing-gate`; the agent checked nothing on the bench. The first attempt, below, did not pass.

## Owner-reported results

| Stage | Result |
| --- | --- |
| Offline checks | RC 0 |
| Evidence step | RC 0; 75 run folders, 179 small text files copied, 3,776 files hashed only; branch `claude/ncc5-bench-evidence-20261224T205456` pushed |
| Clean rebuild (`--unattended --batch-populate`) | **RC 0, 8m 49s**, Guide Steps 0 to 10. Step 10: `NCCINST` JOB 894 and `NCCRT` JOB 896 passed, 89 s; `CAMB_LOAD`, `CAMB_OBJ` and `CAMB_JCL` inventories accepted |
| Production selection | RC 2, `PROJECT REGRESSION RESULT: BLOCKED`. mr10 12/12, mr10-coroutines-supported 5/5, bootstrap 149 PASS + 1 expected SKIP, runtime-extensions 17/17, bcpltime 4/4, **bcplqsam 15 PASS + 2 BLOCKED**. The coordinator stopped there, so `coroutines` and `coroutine-contract` did not run |
| Promoted and NCC selection | RC 1. `icint20g` passed 9/9, then the coordinator crashed with `NameError: name 'suite' is not defined` in `parse_icint20g`. No later suite ran, including 020 and 021 |

## Causes and corrections

- **Crash:** the NCC.3 coordinator change put the check `nc3.check_evidence(...)` for the promoted NCC suites in `parse_icint20g`, where `suite` does not exist; it belongs in `parse_promoted`. Moved there. A repository-wide scan of every Python file under `tools/` found no other undefined name. `test_registry_ncc5.py` now reads suite 021 evidence through `parse_promoted` (and fails closed on a wrong or missing job receipt), and checks that `parse_icint20g` uses no undefined name. The existing ICINT20G parser test that had been erroring now passes. **Qualification:** the moved check has never run on real evidence; its first real use is the next regression.
- **BLOCKED device cases:** the answer "without the device cases" left cases 175 and 176 BLOCKED, so that selection could not pass. The script now offers only the run that includes `--allow-device` and says why.
- **Stray `FETCH_HEAD` in the checkout root:** no script in the repository creates it, and none was found that writes into the checkout root. It was already there before the rebuild. The gate now prints a read-only probe of it whenever it exists; the cause is still open.

## Next

Run `bash tools/checks/run-ncc5-closing-gate --regression-only`. It reruns the whole regression, so the production selection that stopped early is run again in full. Because this is a rerun after a rebuild that passed, the final record must say so and must not call it one uninterrupted campaign.

## Second attempt (`--regression-only`, main 8bcb0640), owner-reported

| Selection | Result |
| --- | --- |
| Production (8 suites, device cases included) | **PASS**; the only SKIP is bootstrap 083. Summary `workarea/project-regressions/20261224T213506Z-27614-rl6l2wnu` |
| Promoted 011 to 016 | PASS: icint20g 9, icint20-interp 42, native-float 5, native-checking 30, native-compiler-build 8, native-runtime-candidate 17 |
| 017 native-compiler-equivalence | **FAIL 15 of 18**: NC2VISIT-OFF, NC2VISIT-P and NC2VISIT-CP failed. The coordinator stopped there, so 018 to 021 did not run. Summary `workarea/project-regressions/20261224T214628Z-48645-7b_8noxo` |

The `FETCH_HEAD` probe: an empty file dated 20 December, so the gate did not create it. The cause of the 017 failures is **not yet established**: the paste gives no reason. Read-only `tools/checks/show-ncc017-failure` prints the error line, the two jobs' summaries and diagnostics.

## Input exposure found by the offline check

A clean rebuild deletes `workarea/`, so any suite that reads an input from a named `workarea/` folder breaks after it. Suite 020 built its decks from `workarea/ncc2-entry-z6_ra7fk/NC2CGB/candidate.intcode`, which the rebuild had removed; it would have failed its deck preparation. The JOB 606 image now comes from the committed seed copy (same SHA-256, still checked by `candidate()`), with the workarea path only as a fallback; tests cover it. Suite 017 does not read that path (it builds its own image); `run-ncc2-visits` still names `workarea/ncc2-sites-yk1z7yz_`, but only for its own offline panel, not for the suite. Suites 018, 019 and 021 name no `workarea/` input.

## How the runs combine

If 017 to 021 pass in a `--ncc-only` run, the gate result is the combination of: the clean rebuild (8m 49s, RC 0, main e6bbb7b6), the production and promoted 011 to 016 results of the run at main 8bcb0640, and the 017 to 021 run. That is **not one uninterrupted campaign**, and the closure must say so.

## Suite 017 failure, owner extract at main 1b68136f

`show-ncc017-failure` (run folder `run-58rewr3e`, revision 8bcb0640) gave the error `OFF SRCIT differs from the approved site fixture`. NC2SITES (JOB 1862) returned RC 0000 in every step with only normal linkage-editor lines, and NC2RUN was never submitted. The failing check is the digest of the freshly generated `SRCIT` against `visits-624.json`. The missing `workarea/ncc2-sites-yk1z7yz_` is **not** read by suite 017 (it is the old input of the standalone `run-ncc2-visits` tool), so this is not that exposure. The same check passed on 23 December (JOB 644, 12f3d03), and JOB 624 on 22 December matched it, so a date in the text is unlikely. The compiler image passed its pinned-image check in this run, so the difference comes from something else in the run. `tools/checks/show-ncc017-sources` (read-only) prints actual against frozen digests for all twelve artifacts and the generated text, to show whether the source text, the objects or both differ. The fixture is not to be refreshed to make the case pass.

## Cause of the suite 017 failure: the compile date

`show-ncc017-sources` (run-58rewr3e, main 6f4b0141) showed all 18 artifacts of OFF, P and CP differing from the JOB 624 digests with identical byte counts, and `SRCIT` equal to `SRCNT` in each mode. The OFF text begins its section header with `DC X'0B4040F2'`, `X'F440C4C5'`, `X'C340F2F6'`: a length byte 0B and `  24 DEC 26`, the job's own DATE as the compiler stamps it. The date therefore enters the generated source and every object. The digests in `visits-624.json` were frozen from a job that compiled on **23 DEC 26** on the MVS clock; JOB 644 of 23 December (JES summary `23 DEC 26`, run 5900rvco) matched them for that reason, and the run of 24 December could not. This is not a compiler change: the compiler image passed its pinned-image check, and the other fifteen cases passed.

Fix, keeping the test strict: `fresh_objects` reads the job's own date from the NC2SITES receipt, requires exactly one 0B-prefixed stamp of that date in each artifact (in the assembler source it is spread over `DC X'hhhhhhhh'` cards), replaces only that stamp by the frozen date (`FROZEN_DATE`, `  23 DEC 26`), and compares with the unchanged `visits-624.json` digests. The objects transferred to MVS for NC2RUN are the fresh ones, unchanged. `prove-ncc017-date` applies the same replacement read-only to an existing run folder and exits 0 only if all 18 digests then match; `run-ncc5-closing-gate --ncc-only` runs it first and offers suites 017 to 021 only if it passes. If the proof fails, the cause is something other than the date and the fixture is still not to be refreshed.

Other frozen digests: only `visits-624.json` pins compiler output. The NCC.3 and NCC.4 suites already take the date from the job receipt.

## Second finding: the assembler's own date

`prove-ncc017-date` at main ff6e6ae2 (owner-reported, run-58rewr3e): 12 of 18 artifacts matched the frozen digests after the section stamp was replaced: all six SRC files and the four direct objects (OBJID, OBJND). The six assembled objects (OBJIT, OBJNT in OFF, P, CP) still differed. Their END record reads, in EBCDIC, `15741SC103 020126358`: the assembler's translator id 5741SC103, version and level 0201, and the date 26358 (yyddd, 24 December 2026). IFOX00 stamps its own run date there, so JOB 624's field was 26357. The gate stopped at the proof, before any MVS job, as designed. The rule is extended for assembled objects only: exactly one END record, exactly one translator IDR date in it equal to the job's own date as yyddd, and only those five digits replaced. This is an inference from the printed record until the proof passes on the run folder.

## Third attempt (`--ncc-only`, main 955d7cd1), owner-reported

The date proof passed 18 of 18. Suite 017 passed 18/18, 018 13/13, 019 4/4 and 020 2/2. Suite 021 `native-build-cycle` failed 0 of 4 with no reason in the paste; this was its first run as a suite. Total 22m 50s, which suggests the failure came early. Coordinator summary `workarea/project-regressions/20261225T012235Z-74944-hqxwktcm`. The cause is **not yet established**; `show-ncc021-failure` (read-only) prints the suite's own summary reasons, the runner log and each job's JES summary and diagnostics. The gate's Summary line printed `rebuild=0 production=0` for stages the option had skipped; it now prints `skipped (--ncc-only)` and so on, and `--build-only` runs suite 021 alone.

## Suite 021 failure: strict decoding of the printer report

`show-ncc021-failure` (main e6f44d0f) showed NCCRT submitted as JOB 1896 and then `'utf-8' codec can't decode byte 0xbd in position 59187` while its report was read. NCCAPP, NCCREB and NCCMOD were never submitted and all four cases carried that one reason; JOB 1896's own result was never judged. The NCCRT report holds an IEBPTPCH dump of the library object, whose raw bytes are not UTF-8. The shared `execute` helper of `run-ncc1-startup-build` decoded subprocess output strictly; the owner-bench scripts and `judge-ncc5` already tolerated such bytes (PR 119), and suites 018 to 020 print no raw bytes, so only this path failed. `execute` now decodes with replacement. No check reads those bytes (they match ASCII text, and binary decks travel as hex dumps). The coordinator already reads logs with replacement; the receipt reader in `check_evidence` now does too. A test runs `capture` and the judge for all four jobs against reports that contain `0xBD`, `0xFF` and `0x80` and also fails without the fix. The same helper serves suites 017 to 020, so they gain the same tolerance.

## Final runs (owner-reported)

- `--ncc-only` at main 955d7cd1: the date proof passed 18 of 18, then suites 017 (18/18), 018 (13/13), 019 (4/4) and 020 (2/2) passed; 021 failed 0 of 4 (22m 50s in all). Coordinator summary `20261225T012235Z-74944-hqxwktcm`.
- The cause was the strict UTF-8 decoding of the NCCRT report in the shared `execute` helper (byte 0xBD in the library object dump); NCCRT (JOB 1896) was never judged and the other three jobs were not submitted. Fixed in PR 139.
- `--build-only` at main f9e00cc0: suite 021 **PASS 4/4**, `NCCRT` JOB 1898, `NCCAPP` 1899, `NCCREB` 1900, `NCCMOD` 1901. Coordinator summary `20261225T025513Z-3890-hraofzrh`. The Summary line reads `promoted=0` and the skipped stages as skipped.
- Evidence collected by the gate's final stage is in PR 140.

## Revision notes
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): second attempt, input exposure and run combination.
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): cause of the 017 failure (job date stamp) and the date-stamp comparison.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): translator IDR date in assembled objects.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): third attempt, suite 021 failure extract, `--build-only`, honest Summary line.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): suite 021 cause (strict decoding of the printer report) and fix.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): final runs and the combined gate status.
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): record created.
