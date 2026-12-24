# NCC.5 — closing gate, first attempt (D6)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-24; owner direction and the separate Y answers are recorded in the owner's transcript below

**Status** — Gate **not passed**. The clean rebuild passed. The full regression did not complete. Results are owner-reported from `tools/checks/run-ncc5-closing-gate` at main e6bbb7b6; the agent checked nothing on the bench.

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

## Revision notes
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): record created.
