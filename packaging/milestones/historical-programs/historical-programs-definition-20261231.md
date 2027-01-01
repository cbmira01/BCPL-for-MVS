# Historical Programs milestone — definition (not open)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: define this milestone and do not start it (31 December 2026 23:29Z)

**Status** — **DEFINED, NOT OPEN.** A definition only. Nothing here has run, no bench script exists, and no implementation is started. Opening the milestone, and each bench round in it, needs the owner's separate yes. Source read at `main` 22c50b1. Statements not checked against a source or a run are marked as **questions** or **[unverified]**.

## Goal

Compile historical BCPL programs with `CBRCOMP`, run them where possible, and record what works and what does not, with reasons. Publish what works, as far as rights allow.

## Starting point

`richards-bcpltape/` is preserved as historical evidence and holds the sources the project already has (for example `bcplib`, `info`, `km10`, `mr10`, `sys1`, `sys3`; **questions**: which hold programs rather than system code, and which are already covered by tests). Start with what is in the repository. Nothing is added from elsewhere at the start.

## Provenance and rights

For anything outside `richards-bcpltape/`, **provenance and redistribution rights are a question to settle before a copy is committed.** The recorded position is not widened: the license of the project's own work implies nothing about historical redistribution ([LICENSE.md](../../../LICENSE.md), [THIRD-PARTY-NOTICES.md](../../../THIRD-PARTY-NOTICES.md), [PUBLIC-RELEASE-AUDIT.md](../../../PUBLIC-RELEASE-AUDIT.md)). The owner handles rights personally. Preserve original inputs unchanged; keep original sources, generated transformations, reconstruction and new extensions apart.

## Questions

| Q | Question |
| --- | --- |
| Q1 | Which programs in the repository are complete user programs, and which need a library or system layer that does not exist here? |
| Q2 | Where `CBRCOMP` rejects or miscompiles one, is the cause a dialect difference, a missing library or a compiler defect? |
| Q3 | Does an unchanged program need edits (header, I/O, globals) to run? Edits are recorded as a separate transformation, never over the original. |
| Q4 | Which results may be published, and in what form (a list of what compiles and runs, or also the programs)? |

## Marches (proposed)

| March | Content | Needs |
| --- | --- | --- |
| HP.0 | Offline: inventory the candidate programs in `richards-bcpltape/` with provenance notes; select a first panel; no copies, no bench. | Owner opens. |
| HP.1 | One bench round: compile the panel with `CBRCOMP`, record outcomes per program, using job-private datasets. | Owner's yes. |
| HP.2 | Run those that compile, compare with the known output where it exists; classify failures (Q2). | Owner's yes. |
| HP.3 | Results record, a catalogue of what works, closure. Any publication decision is the owner's. | Owner's closure. |

## Rules (proposed)

| ID | Rule |
| --- | --- |
| H1 | Historical inputs are never modified; transformations are separate files with their provenance. |
| H2 | Nothing from outside the repository is committed until its provenance and rights are settled by the owner. |
| H3 | A failure is recorded with its cause or "cause unknown"; no compiler change is made inside this milestone (a defect becomes its own decision). |
| H4 | Results use WORKS, WORKS WITH LIMITS, DOES NOT WORK, BLOCKED or NOT RUN. |

## Out of scope

New programs, porting to other systems, and any change to the compiler.

## Owner approval

None yet; the milestone is **not open**.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): definition written; milestone not open.
