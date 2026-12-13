# CBR.9 B4 and round C evidence: clean rebuild and full regression on the restored system

**Status** — B4 PASSED (34/34) and round C PASSED as expected (owner-reported target evidence), 13 December 2026; D12, D5, D7, D8 and D1 step 2 remain open
**Prepared by** — Claude Code (Claude Sonnet 5.5), 13 December 2026; owner direction and approvals recorded below

Governing records: [opening](cbr9-opening-20261212.md) (D1 to D8) and [restored-build design](cbr9-restored-build-design-20261212.md) (D9 to D13). The owner approved D9 to D13 ("Ah that's it; proceed", 12 December 2026), directed the one-command rebuild with a single `Y` acknowledgment (13 December 2026), and ran both rounds himself.

## B4: clean unattended rebuild

`tools/reconstruction/run --run` on `main` `592593c9` completed **34 of 34 operations PASS**, including stage 6B (restored `CAMB_LOAD(ICINT20G)` and `CAMB_INTCODE(RSTCOMP)` built from tracked sources). Step 05 RC 2 is the expected populate exception. Jobs: ICINT19 5423, CAMBCOMP 5443, Core Runtime 5473, BLIB 5475, BCPLCO 5477, COROUTIN 5479, BCPLDEMO 5485, BCPLTIME 5487, BCPLQSAM 5489.

Three earlier live attempts failed part-way and were repaired before the passing run. Each left MVS partly built; the passing run started from zero.

| Attempt | Failed at | Cause | Fix |
| --- | --- | --- | --- |
| `20261213T004548Z-4x9e7jyr` | step 20 | contract pointed at the pre-relocation fixture path | PR 82 (plus a test that every contract path exists) |
| `20261213T011447Z-6oo4b0we` | step 20 | verifier required a `CODE=0` line that `compile-mvs` never prints | PR 83 |
| third attempt | step 25 | strict UTF-8 decoding of the BLIB job report | PR 84 |

A transient JES idle-guard block earlier in the day was read-only diagnosed (two CLEAR samples) and no guard change was made.

## Round C: regression on the rebuilt system

`tools/checks/run-cbr9-round-c` on `592593c9`; output saved to `mvs-state/cbr9-round-c-20261213-105946`. C0 PASS (`ICINT20G` and `RSTCOMP` present).

| Suite | Result | RC | As expected |
| --- | --- | --- | --- |
| mr10 | 12/12 PASS | 0 | yes |
| mr10-probes | 7 PASS, 1 FAIL, 3 other | 1 | yes (known `10-coroutines/fixed-stack-producer-consumer`, CODE -1; D6) |
| mr10-coroutines-supported | 5/5 PASS | 0 | yes |
| coroutine-contract | 2/2 PASS | 0 | yes |
| icint20g (image `RSTCOMP`) | 7/7 PASS | 0 | yes |
| bootstrap (default host) | 149 PASS, 1 SKIP (083) | 0 | yes |
| bootstrap (`CAMBRIDGE_HOST=icint20g`, image `RSTCOMP`) | 149 PASS, 1 SKIP (083) | 0 | yes |
| runtime-extensions | 17/17 PASS | 0 | yes |
| bcpltime | 4/4 PASS | 0 | yes |
| bcplqsam | 15 PASS, 2 BLOCKED (175, 176) | 2 | yes |
| coroutines | 13/13 PASS | 0 | yes |

Every result equals the pre-rebuild baseline (`mvs-state/cbr9-baseline-regression/`).

## Not demonstrated

- Cases 175 and 176 (`qsam-fb80-sysout-punch`, `qsam-fba133-sysout-printer`) did not run (BLOCKED; JES device cases). D5 asks for a run once with `--allow-device` or a documented excuse.
- The default `CAMBRIDGE_ICINT20_IMAGE` is still `CBR6COMP`; the icint20g and bootstrap runs above selected `RSTCOMP` by environment. D12 switches the default.
- The resident `CAMBCOMP` path is unchanged and still hosted by ICINT19 (D1 step 2 is a separate owner decision).
- Native compiler execution is outside CBR.9 scope and is not claimed.
- Instrumented storage reclamation (083) remains a SKIP.

## Next

D12 default switch (own PR); D5 decision on 175/176; D7 ledger reconciliation and D8 documentation; D1 step 2 decision; then a closure proposal for owner acceptance. CBR.9 is not closed by this record.

## Revision notes

- None yet.
