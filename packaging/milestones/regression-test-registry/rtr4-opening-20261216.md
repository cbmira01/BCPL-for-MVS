# Regression Test Registry — RTR.4 — Documentation and acceptance

**Status** — OPEN by owner direction, 16 December 2026 EST. Owner approved D7 and future inventory growth.
**Prepared by** — ChatGPT Codex (GPT-6), 16 December 2026. The owner approved opening in the RTR.4 handoff.

This is the final march of the [milestone](milestone-regression-test-registry.md).
The [contract](rtr0-contract.md), [MR10 disposition](rtr0-mr10-study.md)
and subsequent accepted records govern. The opening base is GitHub main
b86712d20633ea05059b007c0e485136c581a333. No open PR was found.
The workflow table still lists earlier Claude tasks. Check and reconcile
those rows before touching the listed files.

## Evidence carried forward

[RTR.3 closed without qualification](rtr3-closure-20261216.md).
At e0e611b440dde684f9c175f7692ffaa4b8e6f86b the owner reported 19 ordinary
matches and a separately authorized BCPLQSAM 17/17, both campaign RCs zero.
The raw archives remain on Morkies. Keep the jobs 8826/8827 replay qualification
alongside the later uninterrupted build result. Neither proves native compiler execution.

At opening the agent ran check-registry (16 suites, 320 owners, 329 references,
11,220 citations in 449 files), 45 registry tests and eight bench driver tests.
All passed offline. These inventory counts do not measure suite acceptance.

## Approved D7 disposition

The coordinator and registry_adapters.py cross-check the following 15 TSVs.
The native checks use run-suite. Paths are relative to the repository root.

| Input | Ordered rows | Consumer and information to preserve |
| --- | ---: | --- |
| mr10-kit-compiler/tests/00-regression-panel/manifest.tsv | 12 | run-regression-panel, release.py, create-release and mr10-exp-source-check use the panel with its JCL. Preserve extras, compile arguments, expected files and codes. |
| mr10-kit-compiler/tests/10-coroutines/supported-manifest.tsv | 5 | run-supported-coroutines.py needs source and oracle. |
| mr10-kit-compiler/tests/dev-probes-manifest.tsv | 17 | check-mr10-dev-probes-manifest.py and run-dev-probes need engine, interpreter, modules, DD bindings, input, code, oracle, artifacts and verification state. Eleven accepted rows cover selections 003 and 004. Six remain outside active numbering. |
| tests/suites/{bootstrap,runtime-extensions,bcpltime,bcplqsam,coroutines}.tsv | 150, 17, 4, 17, 13 | run-suite validates directories, profiles, prerequisites and policies. Preserve tags for --tag. |
| tests/suites/coroutine-contract.tsv | 2 | run-co6-contract-regressions.py needs paired drivers and oracle paths. |
| tests/icint20g/manifest.tsv | 9 | run-icint20g-regression uses steps and PARM in one job. Preserve check descriptions and malformed inputs. |
| tests/{icint20-interp,native-float,native-checking,native-compiler-build,native-runtime-candidate}/manifest.tsv | 42, 5, 12, 8, 17 | run-promoted-suite checks IDs and fixture lists. Preserve descriptions separately from executable judgments. |

No production TSV writer was found. Tests use copies, synthetic rows and
mutations. Preserve the independent RTR.0 tables and RTR.2 listing.
Release manifests and dataset definitions have separate purposes.

Owner decision, 16 December 2026. Use YAML for active membership,
order and ownership. Move missing fields before retiring readers. Keep a
checked MR10 panel export for distribution. Retire the other TSVs after migrating their consumers, except for development recipes. Keep unverified probe recipes
outside active membership. Preserve independent executable checks, oracles,
and historical snapshots. Do not regenerate evidence from current YAML. Protect the frozen RTR.0 baseline permanently and permit additions without rewriting it.

## Work and acceptance

| Area | Required evidence before requesting closure |
| --- | --- |
| D7 | Owner disposition per family, consumer and distribution checks, equivalent ordered inputs and rejection of drift. |
| Operations | Update test, registry, runner, packaging and rebuild guidance. Verify examples offline. Cover selectors, profiles, authorizations, progress, evidence and shared failures. |
| Maintenance | Demonstrate an addition and retirement in temporary tests. Reserve IDs and aliases permanently. Protect frozen history while permitting approved additions. Review adapters, units and gates. |
| CI | Exercise full registry checks including history and parity. Keep independent checks and report DEBUGINT separately without changing it. |
| Target | Carry forward RTR.3 where behavior is unchanged. Preserve 003-0001 CODE=-1 and its two continuation rules, 002-0005, 083, 160/161, 175/176 guards, 194–197 and all shared units. Seek separate authority for any justified target work. |
| Closure | Record per-suite evidence, limitations and owner acceptance of RTR.4 and RTR before closing either. |

Retain run-rtr3-bench for reproducing its accepted round. Use the coordinator
for routine operation. No JES, device operation, dataset change, CBRCOMP
execution or NCC.0 opening is authorized here.
