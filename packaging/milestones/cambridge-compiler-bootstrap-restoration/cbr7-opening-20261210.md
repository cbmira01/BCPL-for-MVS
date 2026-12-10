# CBR.7 — Checking and Counting

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — Opened by owner direction, 10 December 2026 EST; CLOSED (qualified), see the [closure record](cbr7-formal-qualified-closure-20261210.md). This record itself authorized no MVS job, allocation, installation or promotion.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction recorded below

## Owner direction

After the merge of PR 18 (CBR.6 additive install evidence) the owner directed "let's open CBR7 right now" (10 December 2026 EST). This opens the march only. Allocation of globals or X-class instructions, promotion and any change of the `/N` default each need a separate owner approval. The design note proposes no allocation.

## Baseline

Opened from `main` at `8e37323` (merge of PR 18), which follows the [CBR.6 qualified closure](cbr6-formal-qualified-closure-20261210.md). No pull request was open and the [agent workflow status record](../../operations/agent-workflow-status.md) showed no in-flight work.

Prerequisites CBR.4 to CBR.6 are closed (qualified). CG370 changes continue to be made in the job-private candidate; the installed `CAMB_LOAD(ICINT20F)` and `CAMB_INTCODE(CBR6COMP)` members from the CBR.6 additive install are not changed by this record. `CAMBCOMP` remains the default.

## Governing authority

- [Approved checking and counting architecture](cbr0-checking-and-counting-architecture-20261129.md) (CBR.0), design decision 12.
- [Milestone CBR.7 section](milestone-cambridge-compiler-bootstrap-restoration.md#cbr7--checking-and-counting).
- [Native stack architecture](cbr0-native-stack-architecture-20261128.md), [stack-check checkpoint](../../architecture/stack-check-contract.md), and the earlier [coroutine checked-stack and counting records](../coroutines/co1-ck-d-shared-checked-entry-and-counting-investigation-20261112.md) (owner-reported prior evidence at its stated scope).

## Scope

In scope: native C, K, P, CK and CP generation options on both object-generation paths: real inline counter accumulation in the `S.COUNT` (+20) and `S.STKCKCOUNT` (+80) entries of `bcplmain.asm`; the checked-entry logic shared by +60 and +80; controlled stack overflow; historical `MAPSTORE` reporting of the counts; the `PUTFW(#XAAAAAAAA)` literal of `GENSTKCK1`, carried in from CBR.6 because the decimal INTCODE writer cannot represent values at or above 2^31.

Out of scope: native compiler execution or self-compilation, a separate profiler database, changing the `/N` default, CG370 candidate promotion, installing or modifying resident objects, floating literals at or above 2^31 (report-only, as at CBR.6), and untested option combinations beyond CP.

## Workflow

Work is batched by bench round: one case matrix, one probe and test bundle and one consolidated operator script per round; the owner's combined output is analyzed in one pass.

| Stage | Content | Gate |
| --- | --- | --- |
| 1 | This record and the [design note](cbr7-design-note-20261210.md): counter and overflow details, checked-entry reconciliation, probe matrix with independent expected counts. One pull request. | Owner approval of the design choices D1 to D4. |
| 2 | Offline implementation and preparation by the agent: `CNTIMPL`/`STKCIMP`, shared checked entry, candidate profile for the literal, probe programs, independent count model, one consolidated operator script. | Offline checks; the owner reviews the pull request. |
| 3 | Bench round A: C, K, P, CK, CP on both generation paths; raw count-word comparison, `MAPSTORE` output, valid entry, controlled overflow, uninstrumented regression. | Owner runs and pastes output. |
| 4 | Round B if needed (coroutines, boundary and negative cases, repairs), then evidence records. | Owner runs. |
| 5 | Closure record. | Owner acceptance. |

Each stage that changes the repository is one short-lived `claude/` branch and pull request, merged by the owner.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): status line updated at closure.
