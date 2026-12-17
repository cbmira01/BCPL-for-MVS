# Clean-room Step 6 repair and pre-NCC baseline

**Status** — Standalone maintenance closed on 17 December 2026 by owner direction. NCC remains unopened.

**Prepared by** — ChatGPT Codex (GPT-6), 17 December 2026

## Failure and repair

At 4a585927 the owner reported CAMBBLD job 9865 completing all 20 steps at RC 0. CAMBCOMP job 9867 then failed S806-04 loading ICINT20G. The driver stopped at Step 6 with RC 2 before either panel. The automated procedure omitted the restored compiler installation in the [manual procedure](../../docs/Manual-Rebuild-BCPL-for-MVS.md).

Commit 5b2ca044 restored that build between CAMBBLD and the first compilation and required both CAMB_LOAD(ICINT20G) and CAMB_INTCODE(RSTCOMP). [DR.5 run 11](https://github.com/cbmira01/BCPL-for-MVS/actions/runs/49999504663) exposed nine failures in the full-driver test fixture. Commit 8fdde790 supplied the missing command and library responses.

## Agent verification

All 24 focused rebuild tests passed locally. At `8fdde790a3e44508580853a566c890dbc70d2f3e`, [DR.5 run 12](https://github.com/cbmira01/BCPL-for-MVS/actions/runs/49999914583) passed all ten offline gates, including 1,035 host and 813 distribution and packaging tests.

## Owner-reported Morkies results at 8fdde790

The fresh rebuild completed Step 9 in a total of 11m 52s, RC 0. BOOT_OBJ passed the exact ten-member inventory. EXT_OBJ listed BCPLDEMO, BCPLQSAM and BCPLTIME. Registry and coordinator checks both returned RC 0.

| Selection | Suites | PASS | Expected SKIP | FAIL | BLOCKED | RC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Production including BCPLQSAM devices | 8 | 219 | 1 | 0 | 0 | 0 |
| Promoted Cambridge | 6 | 93 | 0 | 0 | 0 | 0 |
| Combined selection references | 14 | 312 | 1 | 0 | 0 | 0 |

The skip was bootstrap 083 (005-0084). Both historical MR10 diagnostic selections were excluded. Counts describe named selections and may overlap in ownership. This campaign does not replace RTR.3 parity evidence.

The owner supplied the rebuild completion output and regression transcript. Bench logs are in `~/bcpl-rebuild.vnEhIAsY`. Coordinator receipts under `workarea/project-regressions/` are:

- Production — `20261217T081233Z-20662-6ctwtcs6/summary.json`
- Promoted — `20261217T082356Z-41758-3_bxcrav/summary.json`

All eight native-compiler-build cases passed. Preserve the earlier replay qualification for jobs 8826 and 8827 and the later uninterrupted [RTR.3 result](../milestones/regression-test-registry/rtr3-closure-20261216.md). The build verifies construction and linkage. CBRCOMP has never run. Native compilation, self-compilation and a fixed point remain unproven. No further maintenance rerun is pending.
