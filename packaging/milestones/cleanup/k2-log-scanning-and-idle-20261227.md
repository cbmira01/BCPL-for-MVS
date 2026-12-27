# Cleanup K.2 — log scanning and idle check

**Status** — K.2 merged (PR 181); bench gate run by the owner on 2026-12-27 (owner-reported, below). Not formally closed.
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

## Bench result (owner-reported, 27 December 2026)

Owner ran `tools/checks/run-cleanup-k2-regression` at main a3b7d06d (clean). Logs: `workarea/k2-regression/20261227T122712Z` on the bench. Offline checks RC 0. Stray `FETCH_HEAD` (0 bytes, 20 December) shown and removed on the owner's Y. JES idle check clear (two `$HASP000 NO ACTIVE JOBS` samples, no unrecognized lines). Full regression with the device cases: **23 suites passed, 0 failed**; the only skip is bootstrap 083, as in the reference run.

| Group | Net of start-up | Reference (12-26 gate, "about") |
| --- | --- | --- |
| Production list | 12m 24s | about 15m 00s |
| Suites 011 to 025 | 35m 48s | about 36m 00s |

Slowest suites, net: native-compiler-equivalence 15m 52s, icint20-interp 9m 46s, bootstrap 5m 56s.

Reading, with what is measured and what is inferred:

- *Measured:* the production list is about 2.5 minutes (17 percent) faster; suites 011 to 025 are within noise of the reference.
- *Caveats:* one run each; the reference times are rounded from memory of the 12-26 run; the start-up subtraction (about 8 s per suite) is an estimate; MVS load differs between runs. The gain is indicative, not a benchmark.
- *Inferred from the code, not measured:* the production list holds hundreds of short jobs (bootstrap alone has 150 cases), where each job's report wait and `job-summary` reread the whole accumulated printer file, so the guarded window helps there. Suites 011 to 025 run few, long MVS jobs, so log scanning was never a large share of their time and the cursor cannot change it. In `icint20-interp` each of the 42 cases is selected on its own (`selection()` defines no shared group), so it appears to be about 42 separate interpreter jobs of roughly 14 s each; the time is MVS execution of the interpreted interpreter on Hercules, plus up to about 2 s of 1.0 s poll granularity per job (an estimated one to two minutes in all). In `native-compiler-equivalence` the run first builds the private compiler image through the MR10 interpreter (`NC2CGB`), then runs the compiler sections (`NC2FRONT`, `NC2TRANS`, `NC2GEN`, `NC2LIB`) and about a dozen further compile, link and run jobs; the Cambridge compiler compiling its own sources under emulation is the likely dominant cost. A per-job timing breakdown from MVS job reports (the existing `tools/tests/profile-native-jes-overhead` approach) would confirm both; it was not run.
- *Not exercised:* the replaced-or-truncated-printer error path and a non-clear idle result did not occur on the bench; they are covered only by the offline tests.

This run also served as the regression after the K.3 deletions: no suite needed a deleted dataset.

## Correction (27 December 2026)

The expectation above that `jes-idle` would now show the lines behind a test 194 refusal was wrong for the echo-timing case: each echo line is recognized on its own, so nothing extra was printed. See the [C7 fix record](c7-idle-echo-fix-20261227.md).

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): added the C7 correction.

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the owner-reported bench result.

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
