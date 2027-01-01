# Front Door milestone — definition (not open)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: define this milestone and do not start it (31 December 2026 23:29Z)

**Status** — **DEFINED, NOT OPEN.** A definition only. Nothing here has run, no bench script exists, and no implementation is started. Opening the milestone, and each bench round in it, needs the owner's separate yes. Source read at `main` 22c50b1. Statements not checked against a source or a run are marked as **questions** or **[unverified]**.

## Goal

Make the repository's first screen useful to a visitor who is not the owner: what this is, whether it works, how to try it, and where the records are. The records stay, but out of the way of the first read.

## Scope

1. **README and top level.** Today the README and the top-level layout read as a project record (`AGENTS.md`, `PUBLIC-RELEASE-AUDIT.md`, `packaging/`, `workarea/`, and others). Propose a short introduction, an honest status line, and links in Diataxis order (tutorial, how-to, reference, explanation).
2. **Repository layout as a visitor sees it.** A map of the directories (compare Owner Review finding 1, which found the README table out of date). Whether any directory moves is a **question**; moving files is a larger risk than rewriting pages and needs its own approval.
3. **Quick start.** One short path from the release zip to a compiled and run program, using the existing guides ([install](../../../docs/product/How-to-Install-BCPL-from-Tape.md), [compile and run](../../../docs/product/How-to-Compile-and-Run-BCPL-Programs.md)). Walking it as a stranger is the separate, shelved Newcomer Trial; this milestone does not need it.
4. **Example programs.** A few good examples that are already tested, taken from the existing suites or the Owner Review programs. Whether the Owner Review programs (untracked by rule) may be committed is an owner decision. Provenance and rights of each example are stated.
5. **Publicity material is not planned.** The owner wants none in the repository.

## Related milestones

Two ideas first listed here are now milestones of their own, defined and not open: [Automatic Checks](../automatic-checks/automatic-checks-definition-20261231.md) (checks on pull requests) and [Problem Reporting](../problem-reporting/problem-reporting-definition-20261231.md) (issue forms, contributor page). Front Door only links to the contributor page and the issue form if those milestones deliver them.

## Questions

| Q | Question |
| --- | --- |
| Q1 | Which findings from Owner Review feed this milestone (for example findings 1, 2, 3 and 6, already fixed or open)? The review is still open and its findings will shape the scope. |
| Q2 | May the README link to records without reorganising directories? Is a `docs/` landing page enough? |
| Q3 | Which examples, and who confirms their provenance and rights? |

## Marches (proposed)

| March | Content | Needs |
| --- | --- | --- |
| FD.0 | Offline: inventory what a visitor sees now; draft the new README, the layout map and the quick start; list candidate examples. | Owner opens the milestone. |
| FD.1 | Offline: examples, links to the contributor page and issue form if the Problem Reporting milestone has delivered them. | Owner's decision on the examples. |
| FD.2 | One bench round only if an example or quick-start step has to be run on MVS to confirm it. | Owner's yes. |
| FD.3 | Results record and closure. | Owner's closure. |

## Rules (proposed)

| ID | Rule |
| --- | --- |
| F1 | Documentation and templates only; no runtime, tape or test change. |
| F2 | Every claim on the front page is true of the current release and links to its evidence; claims beyond the demonstrated scope (AGENTS.md section 6) are not made. |
| F3 | No publicity material; no new rights statement. The recorded position stays as written. |
| F4 | Diataxis for documentation; YAML for configuration. |
| F5 | One task per branch and per pull request. |

## Out of scope

Moving directories (unless approved separately), tape changes, a website, and the rights question.

## Owner approval

None yet; the milestone is **not open**.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): definition written; milestone not open.
