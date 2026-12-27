# Cleanup — failing unit tests on main

**Status** — Investigated 2026-12-27; six fixed on branch `claude/cleanup-unit-tests`, two left for an owner choice.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction: "Let's look at those failing unit tests".

## Count

The full `python3 -B -m unittest discover -s tools/checks -p 'test_*.py'` run (the DR.5 workflow's `unit-tests` gate) gives **6 failures and 2 errors**: 1459 tests in the GitHub run at main a3b7d06d (about 4.5 minutes), 1465 locally at d51ec23f (the extra six are tests added by Cleanup). This matches the 12-26 count. The "4 failures, 1 error" in earlier Cleanup text came from a hand-picked subset of 134 tests and was wrong. The same eight fail in GitHub Actions, so none is specific to an agent's cloud environment. The `DR.5 offline verification` workflow has been red on `main` in every run listed since 25 December.

## Causes

All eight are tests that were written for an earlier state of the repository and not updated when it grew. None is a defect in a tool.

| # | Test | Cause | Disposition |
| --- | --- | --- | --- |
| 1 to 4 | `test_promoted_suites`: `test_ids_unique_and_prefixed`, `test_case_counts`, `test_registered_with_the_runner_identities`, `test_checking_cases_use_the_cbr7_analyzer` | Written when `run-promoted-suite` served five suites. It now serves 17 (NCC, core diagnostics, BSL added), and `native-checking` grew from 12 to 30 cases in NCC.3 (registry suite 014 owns 30). Positional `SUITES[-6:-1]` and a prefix table for five suites no longer hold. | Fixed: assertions scoped to the five original suites, count 30 from the registry, prefix check only where defined, uniqueness across all suites kept. |
| 5 | `test_icint20g_regression.Coordinator.test_suite_registered_last_with_matching_identities` | Positional `SUITES[-7]`; seven suites were added after the five promoted ones. | Fixed: `icint20g` is followed directly by `icint20-interp`. |
| 6 | `test_reconstruction_safety`: manifest operation count | Expected 34; NCC.5 (commit be6fab5) added four Step 10 operations (restore the native compiler; verify load library, objects, procedures) and updated other tests but not this one. Now 38. | Fixed: 38, with the reason in a comment. |
| 7 | `test_ncc5_closing_gate`: selections cover every suite | The NCC.5 closing-gate script predates the four BSL suites (022 to 025), which the BSL.4 gate runs. The test says the gate must cover every suite except two diagnostics. | **Owner choice.** Either exclude the BSL suites in the test (narrows what it claims to cover) or add them to the closed NCC.5 gate script (changes a closed gate). |
| 8 | `test_rtr3_bench`: all selections through the real coordinator (key `native-checking`) | The RTR.3 bench tool compares against the frozen RTR.0 selection (12 `native-checking` cases); the live registry selects 30. | **Owner choice.** Retire the tool and test as a closed historical campaign; or keep them with this key skipped and the reason recorded; or extend the frozen table (alters frozen evidence). |

## Owner decisions (2026-12-27, Cal)

- Test 7: leave the BSL suites out of the test; the closed NCC.5 gate script is unchanged and the BSL.4 gate covers those suites. The test now excludes `bsl-*` suites.
- Test 8: retire the RTR.3 bench driver (`tools/checks/run-rtr3-bench`) and its test. Only history records and one link in `tools/tests/README.md` referred to it; the link now points at the RTR.3 bench record. The tool remains in Git history.
- Full local unit run afterwards (agent-checked): 1457 tests, OK.

## Evidence

Agent-checked: GitHub Actions run 52108320626 (job log); local full run (6 failures, 2 errors, same eight); after the fixes, `test_promoted_suites`, `test_icint20g_regression` and `test_reconstruction_safety` pass (42 tests).

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the owner decisions for tests 7 and 8 and the clean full run.
