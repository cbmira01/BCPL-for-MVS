# Execution Modes EM.3 decisions: document the limits, one model program, two regression cases

**Status** — March EM.3 **OPEN** (opened by the owner 31 December 2026 17:15Z). Decisions recorded; cases 201 and 202 **PASSED on TK5** (owner-reported, 31 December 2026 17:52Z). **The owner's merge of the change that carries this text is the approval that closes EM.3 and the Execution Modes milestone as CLOSED (qualified)**, with the qualifications listed under "Closure" below. `CONVERSE` was run at a 3270 and worked (owner-reported, 31 December 2026 22:49Z).

**Prepared by** — Claude Code (Claude Sonnet 5.5), 31 December 2026; owner direction: the owner's answers on three decision cards, 31 December 2026 17:15Z, 17:24Z and 17:25Z (quoted below)

## Decisions

| # | Decision | Owner answer | Time |
| --- | --- | --- | --- |
| 1 | Close EM.2 (qualified) and open EM.3 as planning only | "Close EM.2, open EM.3" | 17:15Z |
| 2 | What to build into BCPL itself | **"Document the limits only"** (option A). No runtime change, no wait service, no `STOP`/`MODIFY` listener, no attention exit, no new global number or X-class instruction | 17:24Z |
| 3 | Which execution-mode tests join the regression panel | **"Only the two simple ones"**: `CONVERSE` and the stop-by-file loop join an existing suite as ordinary cases; no new suite, registry file or job template. The started task and the 3270 session stay demonstrations; TSO in batch and LINK/ATTACH stay as scripts to rerun by hand | 17:25Z |
| 4 | The model program: `CONVERSE`, a prompt-and-reply loop | Proposed in the options paper (shared project folder, `execution-modes/em3/`) and in the project chat with a request to object; **no objection recorded, no explicit approval either**. Approval is by merge of this change | — |
| 5 | The how-to page *How to Run BCPL in Other MVS Modes*, under `docs/product/` | Same as 4 | — |
| 6 | No interactive test in a standing regression test | "Let's not make an interactive test part of a standing regression test." Read as: the 3270 conversation with `CONVERSE` is a one-time demonstration and is never a regression case or a required step of any regression run; case 201 stays because it runs unattended in batch | 22:41Z |

The tests (EM.1, EM.2) show that every candidate for a runtime change has a workaround or can wait; the owner chose not to build.

## What this change adds

- **Case 201, conversation loop** (`tests/bootstrap/201-conversation-loop`): the one model program. Prompts, reads lines from DD `BCPIN`, answers with upper case, length, word count and reversed text. The same source is run from a 3270 in the how-to page.
- **Case 202, control-record loop** (`tests/bootstrap/202-control-record-loop`): opens, reads and closes `BCPIN` three times, then reads one control record per beat from `BCPINB` until `STOP`. Stands in for the started-task probe; the probe itself stays untracked.
- Registry entries `005-0151` and `005-0152`; `run-test.sh` and `tools/tests/run-suite` accept IDs 201 and 202; three offline unit tests updated for the new counts; counts in `tests/README.md`.
- The how-to page `docs/product/How-to-Run-BCPL-in-Other-MVS-Modes.md` with a link in `docs/README.md`.

## Evidence

Agent-side, offline: `tools/tests/run-suite bootstrap --check` passes (203 cases, bootstrap 152); the fixture-injection step of `run-test.sh` was run against a stand-in JCL file for 201 and 202 and adds the expected `BCPIN` and `BCPINB` in-stream data; `test_stage2b_suite`, `test_registry_plan` and the changed assertions of `test_registry` pass. `check-registry` still reports one unresolved reference in `packaging/milestones/release/rel3-opening-and-path-20261228.md:55` and `test_registry` has one error (`test_growth_and_retirement`, a missing `registry_plan` import) that exists on `main` without this change.

Agent-side and owner-reported evidence are kept apart: this section is the agent's offline work before the bench; the owner's results are in "Bench results" below.

## First bench round: runner fault (31 December 2026, 17:45Z, owner-reported)

The owner ran `em3-run-cases` after PR 241 merged. Both cases ended `native runner RC=65` within seconds, before any job was submitted. Cause, reproduced offline: `tools/bootstrap/run-regression` has its own table of case directories (`CASE_ROOTS`) that did not list 201 and 202, so its `discover()` raised `unowned case`. That blocks **every** numbered native case through this runner, not only the new ones, until the table is fixed. PR 241 changed `run-test.sh` and `run-suite` but missed this third copy of the map, and the offline rehearsal then stubbed the runner and could not see it. The fix adds `(201, 202, tests/bootstrap)` to the table and adds `tools/checks/test_regression_runner_owners.py`, which fails if any registered native case has no owner in `run-regression` (the test fails on the old table and passes on the new). A rehearsal of the whole chain (`run-suite`, `run-production-regression`, `run-regression`, `run-test.sh`) with only the compiler driver and the MVS submit and report tools stubbed passed for 201, 202 and 00 with the fix, produced the expected `BCPIN` and `BCPINB` in-stream data for both new cases, and failed with the same RC 65 on the old table. No job reached MVS in that round.

## Bench results (owner-reported)

After PR 242 merged, the owner pulled `main` (708e1f8d) and ran `em3-run-cases`, which runs `tools/tests/run-suite bootstrap --run --profile production --case 201 --case 202`, on 31 December 2026 at 17:52Z:

| Case | Result |
| --- | --- |
| 201 conversation loop | **PASS**, native runner RC 0, first compile |
| 202 control-record loop | **PASS**, native runner RC 0, first compile |

Totals: PASS 2, FAIL 0, SKIP 0, BLOCKED 0; run-suite rc 0. The expected outputs, worked out by hand before any run, were confirmed. Job numbers and the job reports are in the owner's `workarea/native-regression/201-*/` and `202-*/` and were not pasted into the project; the agent saw only the summary lines. Scope of the result: the production profile with `BOOT_OBJ`, the bootstrap compiler; the installed profile was not run. The 3270 trial of `CONVERSE` is reported in the next section.

## 3270 trial of CONVERSE (owner-reported, one-time demonstration)

On 31 December 2026 the owner built `CONVERSE` into `HERC02.BCPL.EMODES.LOAD` as a new member with the untracked script `em3-converse-build`, at `main` 708e1f8d: jobs 5963 (listing, no `CONVERSE` yet), 5964 (compile), 5965 (`ASMAP` and `LKED` RC 0000, no assembler statements flagged, severity 0) and 5966 (listing, member present), all RC 0000. Then, logged on as `HERC02` with `SYSPRINT` and `BCPIN` allocated to the terminal (`USING(A78)` and `USING(A80)`), the owner entered `CALL 'HERC02.BCPL.EMODES.LOAD(CONVERSE)'` and typed three lines (22:49Z):

```text
 CONVERSE: TYPE A LINE, OR AN EMPTY LINE TO END
 YOU?
hello world
 1: <HELLO WORLD> 11 CHARS, 2 WORDS, BACKWARDS <DLROW OLLEH>
 YOU?
Mixed case 123, ok?
 2: <MIXED CASE 123, OK?> 19 CHARS, 4 WORDS, BACKWARDS <?KO ,321 ESAC DEXIM>
 YOU?
last test
 3: <LAST TEST> 9 CHARS, 2 WORDS, BACKWARDS <TSET TSAL>
 YOU?

 CONVERSE: 3 LINES, GOODBYE
 READY
```

Observed from the screen text the owner pasted: the banner and every prompt appeared before input; each answer matches the program's rule; no line wrapped (the longest answer is 75 characters on the 78-column file); an Enter on an empty line ended the program with `CONVERSE: 3 LINES, GOODBYE` and `READY`; no `/*` was needed; the session was normal afterwards. The owner reported the text only; the agent did not see the terminal. This is a one-time demonstration, not a test (decision 6), and the build route of the how-to page was exercised by the script that makes the same edits.

## Closure

March EM.3 and the Execution Modes milestone are **CLOSED (qualified)** on the owner's merge of this change. Every mode in the opening proposal has a tested answer or is written up as manuals-only, the how-to page exists, one model program and one control-record case are in the Bootstrap suite and passed, and no runtime change was made.

Qualifications carried with the closure:

1. **TSO** (EM.1, works with limits): programs start only through `CALL`; a program that computes without output cannot be interrupted from the 3270, and one attention attempt left the terminal on the X clock for 17 minutes until the operator cancelled the session (cause not established); Attn was not recorded as tested; `TERMINAL SECONDS` is refused; running by name needs a system library or logon-procedure change (not tested).
2. **Started task and long-running** (EM.2): `STOP` and `MODIFY` have no effect and an unanswered `STOP` blocks the next `MODIFY`; only `CANCEL` and a polled control record end the task; with no wait service the loop uses CPU between beats.
3. **LINK and ATTACH**: shared `SYSPRINT` between two attached tasks lost output once, in a run where the caller also failed (not explained); `ESTAE` in the caller untested.
4. **Regression coverage:** only cases 201 and 202 are in the panel and only the production profile has run. Both run unattended in batch. The TSO-in-batch and `LINK`/`ATTACH` probes, the started task and the 3270 session are demonstrations or untracked scripts, by the owner's choice; **no interactive test is part of any standing regression run** (owner, 22:41Z).
5. **Case 202** tests the reading side of a stop-by-record loop; a batch case cannot change its own in-stream data.
6. **Mode 7** (APF, V=R, checkpoint/restart, transaction monitors) is from the manuals only.
7. **CONVERSE at a 3270** worked once (above). It has not been repeated, the 3270 run is not a test, and the terminal facts (upper-case folding, 78-column file, no attention handling) are those of the EM.1 session.
8. **Left on MVS:** `HERC02.BCPL.EMODES.LOAD` (members `EMPROBE`, `EM2SVC`, `EMCALL`) and `HERC02.EMODES.T2OUT`. Cleanup needs the owner's separate Y; nothing is removed by closing. **Later:** the owner deleted both on 31 December 2026 (job 5967), with `IDC0550I` DELETED shown for each (owner-reported, 23:09Z); nothing of Execution Modes is left on MVS.
9. **Not built (owner decision, 17:24Z):** a wait service, a `STOP`/`MODIFY` listener, an attention exit, `TIME` in the installed runtime, line services, full screen; possible later work, each with its own decision and registry entry where numbers are involved.

Downstream obligations: none. The Owner Review milestone is separate and unaffected.

## Observation, not changed

In `bootstrap-toolchain/regression/run-test.sh` the step that adds the `BCPIN` records resolves a case directory with a fixed chain (tests 0 to 145 `tests/bootstrap`, then the other suites, the rest `bcplqsam`). Run offline for 193 it finds no case directory. 193 has accepted evidence, so some other path may serve it; I did not follow it. This change only adds 201 and 202 to the bootstrap branch of that chain.

## Possible later additions (not approved)

A wait service and an operator-command listener (`STOP`, `MODIFY`) as a System Extension with its own global number; an attention exit (`STAX`), after the reason PA1 was ignored is understood; a regression suite for TSO in batch and `LINK`/`ATTACH`. Each needs its own owner decision, registry entry where numbers are involved, and bench round.

## Bench round

The script `em3-run-cases` (untracked, in the project folder) runs only cases 201 and 202 through `tools/tests/run-suite`. It needed, and had, the owner's separate yes for each of the two rounds; the second round is reported above. Later versions of the script also run `test_regression_runner_owners` offline before asking.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): record written.
- 2026-12-31 — Claude Code (Claude Sonnet 5.5): added the first-round runner fault (RC 65) and its fix.
- 2026-12-31 — Claude Code (Claude Sonnet 5.5): recorded the owner-reported pass of cases 201 and 202 (17:52Z) and drafted the closure proposal.
- 2026-12-31 — Claude Code (Claude Sonnet 5.5): recorded the 3270 trial of CONVERSE (22:49Z), replaced qualification 7, and made the owner's merge the closing approval.
- 2026-12-31 — Claude Code (Claude Sonnet 5.5): recorded the owner's deletion of the test library and `T2OUT` (job 5967) under qualification 8.
