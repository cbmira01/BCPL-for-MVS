# Regression Test Registry — RTR.2 — Registry-driven coordinator

**Status** — CLOSED without qualification by owner direction, 15 December 2026 EST

**Prepared by** — ChatGPT Codex (GPT-6), 15 December 2026. Owner direction recorded below.

After independent WSL verification, the owner directed closure of RTR.2 and
publication of the records. Regression Test Registry remains OPEN. The
[opening](rtr2-opening-20261214.md) and [approved contract](rtr0-contract.md)
define this march's offline scope.

## Accepted work

| Revision on main | Evidence |
| --- | --- |
| 11d7c7b8 | [Independent baseline](rtr2-baseline-20261215.md) captured at a7b51d9c before migration |
| 9ecfba51 | [Planner](../../../tools/tests/registry_plan.py) and [parity checks](../../../tools/tests/registry_parity.py) against the frozen RTR.0 tables and compact listing |
| 3731b2a0 | [Coordinator host selection](rtr2-coordinator-20261215.md) |
| [ceadfb49](https://github.com/cbmira01/BCPL-for-MVS/commit/ceadfb49903589ab980950cb768c789137a2724c) | [Selective dispatch, policies and reporting](rtr2-dispatch-20261215.md) |

Named selectors preserve historical campaigns. Numeric suites and families
select owned tests. Individual tests accept registry IDs and permanent aliases.
Shared jobs preserve all outcomes, both identities and separate owner counts.
The old manifests, fixtures, oracles and evidence locations remain in place.

## Owner verification

On Morkies the owner fast-forwarded main from 3731b2a0 to
ceadfb49903589ab980950cb768c789137a2724c and verified the exact revision.
The pull, registry check, 45 focused tests and coordinator preflight all
returned RC 0. The registry reported 16 suites, 320 owners, 329 ordered
historical references and 11,220 historical citations in 449 files.
These counts describe inventory. Acceptance remains separate by suite.

## Agent verification and limits

Both complete host modes and all 32 individual historical suite commands
matched the frozen compact output. Simulated dispatch covered all 320 test
identities. The 1,017 host tests and 813 distribution tests passed.
Eight of nine DR.5 offline gates passed. The [existing DEBUGINT discrepancy](rtr1-verification-20261214.md)
remains separate. The original two-card correction is present, while the
whole-file comparison excludes subsequent CBR.7 changes. The check is intact.

RTR.2 involved no JES submissions, device operations or MVS dataset changes.
Target parity belongs to RTR.3. Preserve the [MR10 diagnostic and stop rules](rtr0-mr10-study.md)
and [compiler-build replay qualification](../../operations/promoted-round-tests-20261214.md)
for jobs 8826 and 8827. Existing target qualifications stand.

## Next work

RTR.3 — Bench parity round awaits owner approval. JES and device operations
require separate authorization. D2's prerequisite for NCC.0 is satisfied.
Neither march is opened by this record. Manifest disposition remains with RTR.4.
