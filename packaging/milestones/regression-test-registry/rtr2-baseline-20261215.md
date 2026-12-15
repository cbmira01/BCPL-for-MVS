# RTR.2 — Accepted coordinator baseline

**Status** — Captured before migration, 15 December 2026 EST

**Prepared by** — ChatGPT Codex (GPT-6), 15 December 2026. Owner direction is in the [opening](rtr2-opening-20261214.md).

After the initial connector review, a full Git checkout succeeded. All checks below ran on clean main a7b51d9cb194cb3f134db713aa84e64b279c752e with the unchanged coordinator. These are agent observations only.

| Host check | Observed result |
| --- | --- |
| run-project-regressions --list and --check | Both RC 0, identical 16 data rows |
| Both modes with each individual historical --suite name | All 32 RC 0, exactly the matching row and mode footer before timing |
| Original inventory() against rtr0-selections.tsv | All 329 references matched by selector and ordered legacy ID |
| tools/tests/check-registry --parity | RC 0, 16 suites and 320 owners |
| test_stage3_coordinator.py | 17 tests passed |

The [listing](rtr2-legacy-list.tsv) contains the exact tab-separated data rows without a header. SHA-256 is `17bd5edae07368a61cfcd1883c978bcd7937f11e8507ee325fa90ce62c88bed2`. Append `PROJECT SUITE LIST: host-only` or `PROJECT SUITE CHECK: PASS` for the mode. Ignore only the variable elapsed time in the final timing line.

Use this fixed listing for compact output and the digest-checked [inventory](rtr0-inventory.tsv) and [selections](rtr0-selections.tsv) for identities, order, policies and units. Verify actual adapter inputs separately. Never regenerate expectations from the migrated coordinator. Migration equivalence remains to be demonstrated. No target execution occurred.

## Owner verification and planner checks

On Morkies the owner fast-forwarded main to 11d7c7b8. Pull, check-registry
and run-project-regressions --check each returned RC 0. The owner confirmed
16 suites, 320 owners, 329 references and 11,216 historical references in
449 files. This verifies the predecessor.

On the working tree based on 11d7c7b8 the agent tested the host planner and
independent comparison. All 25 focused tests passed, including 11 new tests.
The registry check passed. Public suite order comes from the compact listing.
The old coordinator builds its internal dictionary in a different order.
Compare key membership there and verify each ordered test list independently.

The agent ran all nine DR.5 offline commands. All 993 host tests and the
five distribution groups (38, 393, 162, 218 and 2 tests) passed. Coordinator
and bootstrap input checks passed. DEBUGINT returned RC 1 with the existing
BCPLMAIN two-card comparison failure. Its check and evidence remain intact.
Coordinator integration, execution reporting and post-migration verification
remain open. No JES jobs were submitted.

## Revision notes

- 2026-12-15 — ChatGPT Codex (GPT-6) recorded owner baseline verification and agent planner checks separately.
