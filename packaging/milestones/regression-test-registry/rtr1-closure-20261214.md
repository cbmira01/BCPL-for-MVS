# Regression Test Registry — RTR.1 — Registry and validator

**Status** — CLOSED without qualification by owner direction, 14 December 2026 EST

**Prepared by** — ChatGPT Codex (GPT-6), 14 December 2026. Owner approval recorded below.

After reporting the WSL results below, the owner directed closure of RTR.1 and publication of the records. Regression Test Registry remains OPEN. RTR.2 awaits separate approval.

## Accepted scope

The [opening](rtr1-opening-20261214.md) and [approved RTR.0 contract](rtr0-contract.md) govern. The accepted implementation is [bb72edcd](https://github.com/cbmira01/BCPL-for-MVS/commit/bb72edcd4dace57b7c9f0ea8d9cc39b0f7d5e774). It adds the [registry](../../../tests/registry/README.md), validator and host tests. The original coordinator, manifests, fixtures, oracles and evidence remain intact.

## Owner evidence

On Morkies under WSL the owner fast-forwarded main from e7229df8 and checked the exact implementation SHA before running the following offline checks.

| Operation | Reported result | RC |
| --- | --- | ---: |
| Git pull | Fast-forward to bb72edcd | 0 |
| `tools/tests/check-registry` | All 16 selections matched. 320 owners, 329 ordered references, 11,216 historical line/alias pairs in 449 files | 0 |
| `python3 -B -m unittest discover -s tools/checks -p 'test_registry.py' -v` | 14 tests passed in 0.938 seconds | 0 |

## Agent evidence and limits

The [independent verification](rtr1-verification-20261214.md) records per-suite comparisons against the frozen RTR.0 tables, existing manifests and coordinator. The agent repeated the validator and 14 focused tests successfully on the published revision. These counts describe host verification only. No JES jobs ran. Historical acceptance and qualifications stand.

The existing DR.5 DEBUGINT whole-file check also failed on clean e7229df8. It remains a separate maintenance obligation. The full DR.5 workflow did not pass.

## Next march

RTR.2 — Registry-driven coordinator requires host-only listing and check equivalence. Preserve the independent comparison before changing the coordinator. Reserve MVS bench parity for separately authorized RTR.3. Existing manifests remain through parity, with disposition in RTR.4. NCC.0 waits for completion of RTR.2.
