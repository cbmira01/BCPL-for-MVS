# Cleanup K.2 — log scanning and idle check

**Status** — K.2 code prepared on branch `claude/cleanup-k2-log-cursor`; offline checks pass; bench gate not yet run.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction recorded below.

## Owner direction

On 27 December 2026 the owner answered "Agree, proceed" to starting K.1 and K.2. The bench gate (one script, ends with the full regression) still needs the owner's Y inside the script. Nothing is installed or promoted.

## What changed

| Item | Change |
| --- | --- |
| C6 shared helper | New `tools/mvs/printer_session.py`: a per-process guarded cursor on top of `printer-window.py`. A cursor is captured immediately before each JES submission and bound to the job number once its START banner is found. |
| C6 MR10 runners | `tools/mr10/run-intcode` and `tools/mr10/compile-and-run-core.py` capture the cursor in `submit_job`, bind it in `wait_for_new_job` and read only the window in `wait_for_job_report`. A replaced, truncated or rewritten printer file raises an error; there is no fallback for a job that has a cursor. A job without a cursor (for example `--job` resumed from another process) keeps the old whole-file read. New `cursor_args(job)` returns `--cursor-file FILE`. |
| C6 suites 011 to 016 | `tools/tests/run-promoted-suite`, `tools/tests/run-icint20g-regression` and `tools/checks/run-cbr3-fb80` (`report_job`, shared by the CBR tools) pass the cursor to `job-summary`, which no longer rereads the whole printer file. |
| C6 dspal | `submit_and_wait` in `tools/datasets/dspal-core.py` creates a private cursor when the caller gave none and removes it afterwards, so `submit-jcl` and `job-summary` always read the guarded window. Existing callers with their own cursor are unchanged. |
| C7 | `tools/reconstruction/jes-idle` records every console line that is not an accepted idle reply or a fixed command echo (`Observation.unrecognized`) and prints each as `unrecognized console line: ...` in `--live` and `--parse-file` output. The verdict logic is unchanged: no state became more permissive. |
| Gate | New `tools/checks/run-cleanup-k2-regression`: gates, offline checks, FETCH_HEAD shown and removed only on its own Y, JES idle check (4 tries, 20 s apart, every unrecognized line printed, a tool error stops at once), then one coordinator call per suite for the production list (with `--allow-device` on bcplqsam only) and suites 011 to 025. A failed suite does not stop the rest. Per-suite times are printed, gross and net of the coordinator's start-up (about 8 s per call, measured offline), with the 2026-12-26 references (production about 15 minutes, 011 to 025 about 36 minutes). |

Not changed on purpose: `tools/mr10/run-dev-probes` and `dev_probe_extras.py` call `job-summary` after the fact on a job run by another process; they have no submission moment to capture a cursor at. They are listed for the owner as a possible later item.

The coordinator itself stops a call after the first non-passing suite, which is why the gate calls it once per suite.

## Offline evidence (agent-checked)

- `tools/checks/test_k2_log_cursor.py`: 15 tests. The real `run-intcode` and `compile-and-run-core.py` functions with a fake printer: only new bytes are read, no whole-file read for a cursor job, a replaced printer stops with an error, a job without a cursor keeps the legacy read; `dspal` creates and removes its own cursor; `jes-idle` keeps UNKNOWN for an extra console line, records it, stays ACTIVE for a busy system.
- `tools/checks/test_run_cleanup_k2_regression.py`: 10 tests rehearse the real gate script end to end in a throwaway clone with the real coordinator argument parser and dispatch validation (only the final submission replaced): all 23 suites with the correct `--profile` and `--allow-device` flags, failed suites that do not stop the run, FETCH_HEAD removed or kept, a tracked FETCH_HEAD never removed, busy JES, idle tool error, declined regression, wrong branch, modified tracked file.
- Existing related tests give the same results with and without this change (the known baseline failures on `main` are unchanged).
- Not verified: anything on MVS. Real timing gain, real JES behaviour and the real `jes-idle` console lines are for the owner's run.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
