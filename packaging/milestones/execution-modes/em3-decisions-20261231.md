# Execution Modes EM.3 decisions: document the limits, one model program, two regression cases

**Status** — March EM.3 **OPEN** (opened by the owner 31 December 2026 17:15Z). Decisions below recorded; offline work done; **no bench round has run**. Cases 201 and 202 are **PENDING TK5**. Closure is not proposed yet.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 31 December 2026; owner direction: the owner's answers on three decision cards, 31 December 2026 17:15Z, 17:24Z and 17:25Z (quoted below)

## Decisions

| # | Decision | Owner answer | Time |
| --- | --- | --- | --- |
| 1 | Close EM.2 (qualified) and open EM.3 as planning only | "Close EM.2, open EM.3" | 17:15Z |
| 2 | What to build into BCPL itself | **"Document the limits only"** (option A). No runtime change, no wait service, no `STOP`/`MODIFY` listener, no attention exit, no new global number or X-class instruction | 17:24Z |
| 3 | Which execution-mode tests join the regression panel | **"Only the two simple ones"**: `CONVERSE` and the stop-by-file loop join an existing suite as ordinary cases; no new suite, registry file or job template. The started task and the 3270 session stay demonstrations; TSO in batch and LINK/ATTACH stay as scripts to rerun by hand | 17:25Z |
| 4 | The model program: `CONVERSE`, a prompt-and-reply loop | Proposed in the options paper (shared project folder, `execution-modes/em3/`) and in the project chat with a request to object; **no objection recorded, no explicit approval either**. Approval is by merge of this change | — |
| 5 | The how-to page *How to Run BCPL in Other MVS Modes*, under `docs/product/` | Same as 4 | — |

The tests (EM.1, EM.2) show that every candidate for a runtime change has a workaround or can wait; the owner chose not to build.

## What this change adds

- **Case 201, conversation loop** (`tests/bootstrap/201-conversation-loop`): the one model program. Prompts, reads lines from DD `BCPIN`, answers with upper case, length, word count and reversed text. The same source is run from a 3270 in the how-to page.
- **Case 202, control-record loop** (`tests/bootstrap/202-control-record-loop`): opens, reads and closes `BCPIN` three times, then reads one control record per beat from `BCPINB` until `STOP`. Stands in for the started-task probe; the probe itself stays untracked.
- Registry entries `005-0151` and `005-0152`; `run-test.sh` and `tools/tests/run-suite` accept IDs 201 and 202; three offline unit tests updated for the new counts; counts in `tests/README.md`.
- The how-to page `docs/product/How-to-Run-BCPL-in-Other-MVS-Modes.md` with a link in `docs/README.md`.

## Evidence and what is unverified

Agent-side, offline: `tools/tests/run-suite bootstrap --check` passes (203 cases, bootstrap 152); the fixture-injection step of `run-test.sh` was run against a stand-in JCL file for 201 and 202 and adds the expected `BCPIN` and `BCPINB` in-stream data; `test_stage2b_suite`, `test_registry_plan` and the changed assertions of `test_registry` pass. `check-registry` still reports one unresolved reference in `packaging/milestones/release/rel3-opening-and-path-20261228.md:55` and `test_registry` has one error (`test_growth_and_retirement`, a missing `registry_plan` import) that exists on `main` without this change.

**Unverified, owner bench required:** neither source has been compiled or run. **The expected outputs are computed by hand and by a script that does not use the program's code, but they cannot be trusted until a run on MVS has compared them.** A compile error or a mismatch is possible, and the likely places are the first use of `ENDREAD` with a second input DD open (202) and the output of `%S` after in-place upper-casing (201). Owner-reported results will be recorded separately from these checks.

## First bench round: runner fault (31 December 2026, 17:45Z, owner-reported)

The owner ran `em3-run-cases` after PR 241 merged. Both cases ended `native runner RC=65` within seconds, before any job was submitted. Cause, reproduced offline: `tools/bootstrap/run-regression` has its own table of case directories (`CASE_ROOTS`) that did not list 201 and 202, so its `discover()` raised `unowned case`. That blocks **every** numbered native case through this runner, not only the new ones, until the table is fixed. PR 241 changed `run-test.sh` and `run-suite` but missed this third copy of the map, and the offline rehearsal then stubbed the runner and could not see it. The fix adds `(201, 202, tests/bootstrap)` to the table and adds `tools/checks/test_regression_runner_owners.py`, which fails if any registered native case has no owner in `run-regression` (the test fails on the old table and passes on the new). A rehearsal of the whole chain (`run-suite`, `run-production-regression`, `run-regression`, `run-test.sh`) with only the compiler driver and the MVS submit and report tools stubbed passed for 201, 202 and 00 with the fix, produced the expected `BCPIN` and `BCPINB` in-stream data for both new cases, and failed with the same RC 65 on the old table. No job reached MVS in the owner's round, so the cases are still PENDING TK5.

## Observation, not changed

In `bootstrap-toolchain/regression/run-test.sh` the step that adds the `BCPIN` records resolves a case directory with a fixed chain (tests 0 to 145 `tests/bootstrap`, then the other suites, the rest `bcplqsam`). Run offline for 193 it finds no case directory. 193 has accepted evidence, so some other path may serve it; I did not follow it. This change only adds 201 and 202 to the bootstrap branch of that chain.

## Possible later additions (not approved)

A wait service and an operator-command listener (`STOP`, `MODIFY`) as a System Extension with its own global number; an attention exit (`STAX`), after the reason PA1 was ignored is understood; a regression suite for TSO in batch and `LINK`/`ATTACH`. Each needs its own owner decision, registry entry where numbers are involved, and bench round.

## Bench round

One round, run by the owner after merge: the script `em3-run-cases` (untracked, in the project folder) runs only cases 201 and 202 through `tools/tests/run-suite`. It needs the owner's separate yes.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): record written.
- 2026-12-31 — Claude Code (Claude Sonnet 5.5): added the first-round runner fault (RC 65) and its fix.
