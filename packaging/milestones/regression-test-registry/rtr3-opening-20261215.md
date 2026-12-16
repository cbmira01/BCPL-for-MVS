# Regression Test Registry — RTR.3 — Bench parity round

**OPEN** by owner direction, 15 December 2026 EST. Fourth march of the [milestone](milestone-regression-test-registry.md). Prepared by ChatGPT Codex (GPT-6).

GitHub main 45174ae7022332c7b572a0f8dbf36e8626039054 records [RTR.2 closure](rtr2-closure-20261215.md) without qualification. No open PRs or overlapping workflow entries found. The [contract](rtr0-contract.md) and subsequent acceptance records govern. D1–D10 stand. The frozen inventory and compact listings establish selection, while the following owner-reported MVS records establish expected results.

## Independent baseline for named selections

Use [final round C](../cambridge-compiler-bootstrap-restoration/cbr9-boothost-retirement-evidence-20261213.md) at 60819989, [round C detail](../cambridge-compiler-bootstrap-restoration/cbr9-round-c-evidence-20261213.md), the [MR10 study](rtr0-mr10-study.md), [promoted bench](../../operations/promoted-round-tests-20261214.md) and [DR.5 Gate 3](../documentation-refactoring/dr5-final-evidence-reconciliation-and-closure-recommendation-20261127.md). Counts below apply independently per invocation. RC is the expected coordinator RC. Promoted totals are recorded verdicts, not independently recovered exit logs.

| Suite | Expected result | RC |
| --- | --- | --- |
| 001 mr10 | 12 PASS | 0 |
| 002 mr10-coroutines-supported | 5 PASS including corrected 002-0005 | 0 |
| 003 mr10-coroutines | PASS, PASS, FAIL 003-0001, PASS, PASS | 1 |
| 004 mr10-probes | 7 PASS, FAIL 003-0001, 3 NOT_RUN | 1 |
| 005 bootstrap | 149 PASS and SKIP 083 separately for default and explicit ICINT20G/RSTCOMP | 0 each |
| 006 runtime-extensions | 17 PASS including installed BCPLRGS probes 194–197, preserve printed assertions and step receipts | 0 |
| 007 bcpltime | 4 PASS including 160 and 161 | 0 |
| 008 bcplqsam | 15 PASS and BLOCKED 175/176 without devices, separately 17 PASS with authorization at 743eb94e | 2 / 0 |
| 009 coroutines | 13 PASS, three additional owned outcomes under 016 | 0 |
| 010 coroutine-contract | 2 PASS, both sides of each pair | 0 |
| 011 icint20g | 9 PASS in one job, compare original seven separately | 0 |
| 012 icint20-interp | 42 PASS | 0 |
| 013 native-float | 5 PASS | 0 |
| 014 native-checking | 12 PASS | 0 |
| 015 native-compiler-build | 5 build and 3 object PASS | 0 |
| 016 native-runtime-candidate | 17 PASS, 14 owned plus 009-0014 through 009-0016 | 0 |

The original fixed-stack-producer-consumer must genuinely FAIL with interpreted CODE=-1 against its unchanged CODE=0 and ten-record oracle. Require the specific failure reason. The older successful job 5225 predates this disposition. Only named 003 continues through resumeco-chain and create-delete-static-pool. Named 004 leaves those two and 11-getvec-freevec unrun in that order. Round C called these three “other”. The study and stop rule establish NOT_RUN. Keep the six unverified probes excluded.

The promoted run at c5d6b74e supersedes the seven-case count for 011. For 015, jobs CBR8RDC 8826 and CBR5OBJ 8827 ran before the judging crash. Replay at 885e736e established the verdicts. Seek fresh uninterrupted evidence and retain that qualification. Never execute CBRCOMP.

## Operator procedure proposed at opening

1. One WSL driver defaults to offline verification. Pin revision and inputs, check registry, host tests, coordinator and plans. The DR.5 DEBUGINT whole-file discrepancy stays separate and unchanged. After JES authorization verify idle bench, reader, console, printer capture, storage, temporary allocation, IFOX, IEWL and utilities. Check dataset listings and member names against config/dspal.yaml and generated DDs. Listing alone cannot prove object identity.
2. Require reconstructed MR10_LOAD(ICINT19), MR10_SOURCE compiler phases, BLIBI, ICLIB and ICLIBC, fixture DDs, CAMB_LOAD(ICINT20G), CAMB_INTCODE(RSTCOMP), production BOOT_OBJ including BCPLMAIN, BCPLRGS, BLIB, BCPLCO and COROUTIN, extension sources, macros and installed BCPLDEMO for 170. Verify exact DD dependencies before launch. Use production only on numbered native adapters. No installed-r5-t1 substitution, permanent writes or rebuild.
3. Run one coordinator process per named selection with progress. Follow round-c order 001, 004, 002, 010, 011, 005 twice, 006, 007, 008 without devices, 009. Clear inherited overrides for default, explicitly select ICINT20G/RSTCOMP for the second pass. Both now resolve to the restored host. Preserve the default-path check that caught 190–192. Run named 003 separately. Run promoted-bench 011–016, crediting the same fresh 011 receipt if inputs match. Cross-reference DR.5 production coverage without claiming a fresh uninterrupted Gate 3.
4. Exercise numeric suite 004 independently (six PASS including 11-getvec-freevec). Select test 009-0014 without profile, require all eight run-cbr4-integration outcomes, three owned by 009 and five by 016. Fail on any additional failure. Preserve all shared units. These selective invocations have historical case oracles but no pre-migration selector receipts.
5. Separate device phase only with explicit permission. Repeat named 008 with production and --allow-device. Preserve paused PUNCH1 P=Y Q=B, fresh exclusive Q4PUNCH queue check, exact new 172-byte capture and JES receipt. No flush or retry. Printer 176 never starts the punch.
6. Journal revision, effective environment, requests, expansion, owners, commands, RCs, times, JES identities, step codes, output and evidence paths before advancing. Preserve existing runner directories and copy logs, summaries and receipts to a unique mvs-state archive even on failure. Compare ordered outcomes and exceptions independently of adapter judgments. Continue only on exact matches. Stop on discrepancy, uncertain submission or archive failure. Reconcile spool before any authorized retry. Append attempts and distinguish replay, recovery and uninterrupted evidence. Seek owner acceptance per suite before closure.

Historical Gate 3 took 13m40s for eight suites. The earlier authorized QSAM run took 56s. Neither times this round. Count actual submissions separately from outcomes and dataset queries.

## Opening checks and limits

Agent verified registry (16 suites, 320 owners, 329 references, 11,220 citations in 449 files), 45 focused tests and coordinator preflight on the opening revision. No fresh target evidence. The owner subsequently directed implementation of the [bench procedure](rtr3-bench-20261215.md). Git publication, JES and devices require separate authority. Manifest disposition remains with RTR.4. NCC.0 remains unopened.
