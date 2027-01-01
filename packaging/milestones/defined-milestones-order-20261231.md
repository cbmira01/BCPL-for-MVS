# Defined milestones before open publication — proposed order

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: define seven milestones and shelve two ideas (31 December 2026 23:29Z)

**Status** — **A proposal only.** The order and dependencies below are a suggestion for the owner. None of the milestones is open; opening each needs the owner's separate yes. The owner may reorder, merge or drop any of them.

## Defined, not open

| Milestone | Definition | Depends on |
| --- | --- | --- |
| Native Coroutines | [definition](native-coroutines/native-coroutines-definition-20261231.md) | Nothing; a bench trial settles it. |
| Front Door | [definition](front-door/front-door-definition-20261231.md) | Owner Review findings (they shape the README and examples). |
| Historical Programs | [definition](historical-programs/historical-programs-definition-20261231.md) | Rights questions for anything outside `richards-bcpltape/`; no dependency for the first panel. |
| Performance | [definition](performance/performance-definition-20261231.md) | MVS Clock (how time can be measured). |
| Automatic Checks | [definition](automatic-checks/automatic-checks-definition-20261231.md) | Nothing; first make the existing gates green. |
| Problem Reporting | [definition](problem-reporting/problem-reporting-definition-20261231.md) | Owner's answer on code contributions; Front Door links to its page. |
| Final Release | [definition](final-release/final-release-definition-20261231.md) | Content from the others, Owner Review findings, and the owner's version choice. |
| MVS Clock (defined earlier) | [definition](mvs-clock/mvs-clock-definition-20261231.md) | Nothing; fits anywhere. |

## Shelved by the owner, 31 December 2026

- **Newcomer Trial** (an outsider installs from the zip alone on a freshly built TK5): shelved. Not defined.
- **Wait and STOP/MODIFY support** (the extension put off in Execution Modes): shelved. Not defined.

## Suggested order (proposal)

1. **Owner Review** (open) first, because its findings feed Front Door and Final Release.
2. **Native Coroutines**, so the release can state coroutine support truthfully.
3. **MVS Clock**, any time, but before **Performance**.
4. **Automatic Checks** (small, protects every later change) and **Problem Reporting**, at any time.
5. **Front Door** and **Historical Programs**, which are largely independent and can run in either order.
6. **Performance**, after the clock answers.
7. **Final Release** last, since it collects the fixes of the others and needs its own tape (BC0008).

Rights are not a milestone here; the owner handles them personally.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): proposal written.
