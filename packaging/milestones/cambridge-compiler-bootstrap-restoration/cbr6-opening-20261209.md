# CBR.6 — Floating-Point Restoration

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — Opened by owner direction, 9 December 2026 EST; CLOSED (qualified), see the [closure record](cbr6-formal-qualified-closure-20261210.md). This record itself authorized no MVS job.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 9 December 2026; owner direction recorded below

## Owner direction

The owner directed "Let's open CBR6" and, after a workflow discussion, "Proceed with CBR6" (9 December 2026 EST). This opens the march only. It authorizes no allocation, no helper ABI, no MVS submission, no installation and no promotion.

## Baseline

Opened from `main` at `1d697fe`, which follows the [CBR.5 qualified closure](cbr5-formal-qualified-closure-20261208.md). No other pull request was open and the [agent workflow status record](../../operations/agent-workflow-status.md) showed no in-flight work.

CBR.5 evidence applies to the job-private CG370 candidate. Its promotion is not approved. CBR.6 continues to use the job-private candidate; promotion remains a separate owner decision.

## Governing authority

- [Approved floating-point architecture](cbr0-floating-point-architecture-20261129.md) (CBR.0): retain historical READFLOAT parsing; replace the fatal `CAEREPORT(-33)` demotion stub in the MR10 derivative with calls to a narrowly scoped System/370 hexadecimal-floating helper; preserve MR10, ICINT19 and historical sources; allocate nothing without separate approval.
- [Milestone CBR.6 section](milestone-cambridge-compiler-bootstrap-restoration.md#cbr6--floating-point-restoration), decisions 6, 7 and 8.
- [Global Number Registry](../../architecture/global-number-registry.md) and [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md).

## Scope

In scope: floating literals, arithmetic, comparisons, FLOAT/FIX, assignment and vector/global storage, procedure arguments and results, register pressure, and representable-boundary and error behavior, on actual MVS native execution through both the textual CODE and direct SYSGO paths. Host-side literal conversion (READFLOAT in the bootstrap derivative) is distinguished from generated target arithmetic.

Out of scope: native compiler execution or self-compilation, a general floating INTCODE instruction set in MR10, optional System Extension dependencies, CG370 promotion, and restoring the original READFLOAT expressions (CBR.8).

## Workflow

Work is batched by bench round: one case matrix, one probe/test bundle and one consolidated operator script per round. Probes are written as permanent regression cases, and the owner's combined output is analyzed in one pass.

| Stage | Content | Gate |
| --- | --- | --- |
| 1 | Offline investigation by the agent: CGFLOAT/CGFIX sequences, FWSP=96 workspace versus save area and coroutine context, READNUMBER accumulation and exponent edge cases, registry collision review. Output is an independent case matrix and a design note with helper ABI options and a recommendation. | Owner approval of the helper ABI and any global or X-class allocation. |
| 2 | Bench round A: native floating probes through CG370, both generation paths, against independent assembler-derived expectations. | Owner runs; evidence recorded only from owner-reported output. |
| 3 | Implement the helper and replace the stub. | Approved ABI. |
| 4 | Bench round B: literal conversion, boundary and error cases, integer and MR10 regression. | Owner runs. |
| 5 | Closure record. | Owner acceptance. |

Each stage that changes the repository is delivered as one short-lived `claude/` branch and pull request, opened with the owner's authorization and merged by the owner.

## Open choices

1. Helper form: a BCPL- or assembler-side helper behind existing runtime entries versus a new X-class instruction. The agent's lean is to avoid a new X-class instruction unless stage 1 shows it is unavoidable.
2. Order of the design note and bench round A. The agent's lean is design note first.

## Revision notes

None.
