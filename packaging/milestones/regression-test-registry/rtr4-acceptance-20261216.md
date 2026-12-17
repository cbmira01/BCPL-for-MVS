# Regression Test Registry — RTR.4 — Documentation and acceptance

**Status** — [ACCEPTED](rtr4-closure-20261216.md) by owner direction on 16 December 2026 EST.
**Prepared by** — ChatGPT Codex (GPT-6), 16 December 2026. The owner approved the [opening and D7](rtr4-opening-20261216.md), inventory growth and publication.

## Acceptance matrix

| Contract | Evidence | Assessment |
| --- | --- | --- |
| D1–D4 and D10 | [Contract](rtr0-contract.md), [inventory](rtr0-inventory.tsv), [selections](rtr0-selections.tsv) and [registry](../../../tests/registry/README.md). Five families, 16 suites, 320 owners and 329 ordered references. | PASS. Nine repeated references confer no additional ownership. |
| D5 and D6 | Historical alias validation, unchanged fixtures and dual display in detailed listings. The coordinator retains compact defaults. | PASS |
| D7 | Commit 4f4a337f. All fourteen converted tables matched the original ordered rows before removal. The input digest in test_registry.py protects the original fields. Thirteen TSVs retired. | PASS. The MR10 compatibility export is byte-identical. Development recipes remain separate. |
| D8 | [Original disposition](rtr0-mr10-study.md) and [owner bench record](rtr3-closure-20261216.md). Original 003-0001 CODE=-1 FAIL, continued in the named coroutine selection, three NOT_RUN in probes. Corrected 002-0005 passed. | PASS for parity. Six unverified probes remain unnumbered. |
| D9 | Existing runner evidence paths and coordinator summary preserved. Job and step evidence is required per invocation. | PASS |
| Selection and dispatch | [RTR.2](rtr2-closure-20261215.md) and [RTR.3](rtr3-closure-20261216.md). Host examples verified numeric 004 (six), named mr10-probes (eleven), aliases 160 and mr10/bytes, numbered-native family, and 009-0014 (one requested, eight planned). | PASS. All five examples returned RC 0. |
| Target behavior | Owner reported 19 ordinary matches and a separate authorized device campaign at e0e611b4. Both campaigns returned RC 0. Retain 083 SKIP, BCPLTIME 160/161, guarded device cases 175/176 and registrar receipts 194–197. | Accepted RTR.3 evidence carried forward. No fresh RTR.4 target run. |
| Compiler build | [Historical replay](../../operations/promoted-round-tests-20261214.md) for jobs 8826/8827 and subsequent fresh uninterrupted RTR.3 build. | Both records stand. No CBRCOMP execution. |
| Maintenance | Temporary suite and test additions, selection, retirement, alias reservation, order rejection and rejection of an unsupported adapter. [Onboarding procedure](../../../tests/registry/README.md#maintenance). | PASS for registry growth. Executable additions still need a compatible adapter and independent judgment. |
| Operations | [Suite contracts](../../../tests/README.md), [operator guide](../../../tools/tests/README.md), [rebuild](../../../docs/Rebuild-BCPL-for-MVS-from-source.md) and [development](../../../docs/project/How-to-Develop-and-Test-BCPL-for-MVS.md). | Host checks passed. Keep run-rtr3-bench for historical comparison only. |
| CI and distribution | [DR.5 job at 8c5cda4e](https://github.com/cbmira01/BCPL-for-MVS/actions/runs/49930065324/job/153890979424). All 1,028 host tests and 813 release and packaging tests passed locally and on GitHub. Registry, coordinator and bootstrap inputs returned RC 0. | Nine gates passed. Overall workflow FAILED on DEBUGINT alone. |

## Evidence limits and recommendation

The agent checked host inputs, registry parity, documentation examples and CI logs.
Deleting the 13 TSVs removed 305 scanned citations from the opening count of
11,220. The scan counts tracked documents, so additions to the guides also
change it. Frozen identity and selection files remain unchanged. The raw
MVS reports remain on the owner's bench. No target verification, installation,
release certification or historical compatibility claim is added by this march.

The [previously recorded DEBUGINT issue](rtr1-verification-20261214.md) remains
open. The matching gate reported RC 1 and `BCPLMAIN differs from approved
two-card correction`. Its comparison remains unchanged. This is separate
maintenance and requires separate approval.

Recommend accepting RTR.4 and the milestone on the registry contract.
Record the owner's decision before changing either status. NCC.0 remains
unopened.

## Revision notes

- 2026-12-16 — ChatGPT Codex (GPT-6) recorded owner acceptance and closure of RTR.4 and RTR.
