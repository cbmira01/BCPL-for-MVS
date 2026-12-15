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
