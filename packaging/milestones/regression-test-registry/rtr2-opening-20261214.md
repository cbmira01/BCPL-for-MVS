# Regression Test Registry — RTR.2 — Registry-driven coordinator

**Status** — OPEN by owner direction, 14 December 2026 EST

**Prepared by** — ChatGPT Codex (GPT-6), 14 December 2026. Owner direction recorded below.

The owner approved opening the third march and requested discussion before major design choices. The [milestone](milestone-regression-test-registry.md), [approved contract](rtr0-contract.md), [MR10 study](rtr0-mr10-study.md) and [RTR.1 closure](rtr1-closure-20261214.md) govern. D1–D10 stand.

## Opening evidence

GitHub main at a7b51d9cb194cb3f134db713aa84e64b279c752e contains the unqualified RTR.1 closure. No open PRs were returned. The workflow log still awaits RTR.2 approval and has older in-flight entries. No competing RTR.2 work was identified.

Using GitHub file reads, the agent checked both SHA-256 digests against registry_parity.py. An independent YAML and TSV comparison matched the [inventory](rtr0-inventory.tsv) and [ordered selections](rtr0-selections.tsv) for owner order, names, legacy IDs, units, policies and selection positions. The 16 suites contain 320 owners and 329 references including nine repeats. These counts establish inventory only. The full checkout checks remain due.

## Scope

Make the registry authoritative for selection, identity, ownership, policy and reporting. Preserve legacy named campaigns, numeric ownership, family selection, permanent aliases, dual display and independent suite accounting. Identify requested rows and every actual outcome. Keep 160 and 161 in BCPLTIME. Route 009-0014 through 009-0016 through the promoted integration unit with five 016 tests. Preserve all other invocation boundaries.

Preserve the genuine 003-0001 FAIL, campaign-specific continuation and fail-stop behavior, separate 002-0005 and six unnumbered probes. Retain 083 SKIP, device authorization for 175 and 176, guarded punch, registrar evidence for 194–197, profiles and prerequisites. Jobs 8826 and 8827 remain replay-qualified. Keep fixtures, manifests, verdict logic, return codes, oracles and evidence intact.

## Verification and exit

Before coordinator edits, capture accepted host-only list and check behavior from the pinned predecessor. Compare against the digest-checked RTR.0 tables and independent adapter inputs. Never derive expected results from the migrated coordinator. Verify selectors, expanded units, reporting, failure paths and offline equivalence. Record focused tests and applicable offline gates separately. Preserve the existing DR.5 DEBUGINT discrepancy without altering the check.

Owner acceptance is required for closure. No JES, devices, dataset changes, RTR.3 bench round or NCC.0 work is authorized here. NCC.0 waits for completion of RTR.2.

## Owner decisions, 15 December 2026 EST

The owner approved the proposed approach and publication of the records.

- Allow repeated selectors of one type per command. Reject combinations of --suite, --test and --family. Preserve separate named campaigns and distinguish numeric ownership from historical scope.
- Expand an individual request to its required execution unit. Within an ownership plan, run each shared unit once and report every outcome by owner.
- A failure anywhere in that invocation fails it, even if the requested test passes. Keep the existing MR10 campaign handling.
- Preserve compact listings by default. Add --verbose for identities and execution details.

Use a host-only planner in tools/tests/registry_plan.py. Reuse Registry.select, resolve, execution and display. Keep operator options, progress and reporting in run-project-regressions. Add selective dispatch only where required. Test the plan independently before integrating execution.

## Revision notes

- 2026-12-15 — ChatGPT Codex (GPT-6) recorded owner decisions and the [pre-migration comparison](rtr2-baseline-20261215.md).
