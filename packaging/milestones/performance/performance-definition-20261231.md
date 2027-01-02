# Performance milestone — definition (not open)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: define this milestone and do not start it (31 December 2026 23:29Z)

**Status** — **SHELVED by the owner on 2 January 2027 (12:08Z); the definition stays.** It was written as **DEFINED, NOT OPEN.** A definition only. Nothing here has run, no bench script exists, and no implementation is started. Opening the milestone, and each bench round in it, needs the owner's separate yes. Source read at `main` 22c50b1. Statements not checked against a source or a run are marked as **questions** or **[unverified]**.

## Goal

Measure how long compiling and running take, native against interpreted, and record what the numbers mean and what they do not.

## What is compared (proposed)

| Axis | Cases |
| --- | --- |
| Compile | MR10 kit compiler, bootstrap compiler under the interpreter, native `CBRCOMP`, on the same sources and sizes (including a large source such as the compiler itself, if run is practical). |
| Run | The same program as interpreted INTCODE and as native System/370 code. Small kernels (sieve, recursion, string work) and an existing example. |

## Dependency: time on the bench

Hercules runs on a host. Elapsed time depends on the host, its load and Hercules settings, and the guest clock may not run at the host rate. The [MVS Clock milestone](../mvs-clock/mvs-clock-definition-20261231.md) (defined, not open) asks exactly how the guest clock is set and how it advances. Until it answers, results must name the clock they use. The proposed order has the clock first, or the performance results carry that caveat.

## Questions

| Q | Question |
| --- | --- |
| Q1 | Which clock to trust: guest `STCK`/job-step times, JES job times, or host wall time bracketing a job? (Answer depends on the MVS Clock results.) |
| Q2 | How many repetitions, and is the variation small enough to say anything? |
| Q3 | Are results about the system or about the host? Numbers are relative (ratios between modes on one host), not absolute claims about System/370 speed. |
| Q4 | Where do the existing test timings (for example the net times kept in the cleanup records) help, and how far? |

## Marches (proposed)

| March | Content | Needs |
| --- | --- | --- |
| PF.0 | Offline: choose cases, write a measurement plan and a recording format (YAML). | Owner opens. |
| PF.1 | One bench round: a small panel with repetitions. | Owner's yes. |
| PF.2 | A larger round if PF.1 shows it is worth it. | Owner's yes. |
| PF.3 | Results record, a short explanation page, closure. | Owner's closure. |

## Rules (proposed)

| ID | Rule |
| --- | --- |
| P1 | Measure and report; no change to the runtime, compilers or defaults. |
| P2 | Every number states its clock, the host, the container and the number of repetitions. |
| P3 | Claims are ratios on one bench; no claim about real hardware. |
| P4 | Run on isolated or candidate namespaces; no production dataset is overwritten. |
| P5 | Results kept apart: agent-side checks and owner-reported output. |

## Out of scope

Optimising the compiler or runtime (a later milestone if wanted) and comparison with other BCPL systems.

## Owner approval

- 2 January 2027 12:08Z: shelved ("let's shelve problem reporting and performance"). Not open. The definition is kept in the repository and may be taken up again on the owner's yes.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): definition written; milestone not open.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): recorded the owner's shelving; text above unchanged.
