# BSL.0 — Closure record

**Status** — **CLOSED (qualified) by the owner, 25 December 2026** ("Close BSL0, open BSL1", answering the closure proposal below). The seven qualifications below stand. BSL.1 is opened in its [opening record](bsl1-opening-20261225.md).
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction recorded in the [opening record](bsl-opening-proposal-20261225.md)

## What the owner accepted (proposal text, unchanged)

BSL.0 ("Contract and spike") is complete as scoped: the inventory and contract draft exist, the registration mechanism is proved on the bench with the installed native compiler, the global-number ranges are approved and recorded, and the registry now lists the compiler's declarations and G!3 / G!112.

| Exit gate (opening record) | Result |
| --- | --- |
| Approved contract and Registry entries | **Partly.** Ranges approved and recorded; the registry inventory and G!3/G!112 merged (PR 148). The [contract draft](bsl0-inventory-and-contract-draft-20261225.md) sections 2 and 3 (strings, errors, names, headers) are **still a draft**: nothing in them has had the owner's explicit approval beyond D6 and D10. |
| Spike PASS with JES evidence | **Yes, owner-reported.** BSL0A JOB 1906 (26 steps RC 0) and BSL0B JOB 1907 (duplicate export, RC 16 as intended), main 97c2cf3f, evidence in the owner's `workarea/bsl0-round-a-20261225T121015Z` and `workarea/bsl0-spike-2pumbqsx` (untracked, not yet in `packaging/evidence/`). |
| Open questions closed or recorded | Recorded below. |

## Qualifications to carry if accepted as CLOSED (qualified)

1. **Contract text not owner-approved.** Sections 2 and 3 of the contract draft are proposals. BSL.1 begins by confirming them (or the owner may approve them at closure).
2. **Registration needs a per-application table.** No generator exists; the spike's table was hand-written. A YAML-driven generator is BSL.1 work.
3. **Member-name length untested** (8 characters assumed), and identifier length measured only to 11 characters.
4. **Computed references** were searched with grep and an assembler-displacement pattern only; other forms (tables built at run time, generated sources) are not excluded. Duplicate numbers are still rejected at startup (RC 16), which limits the harm.
5. **Headroom is thin.** 73 numbers against about 70 estimated routines; reserve 18; fallback is a family dispatcher for rare routines.
6. **Evidence is on the bench only.** The raw job reports and the duplicate-rejection message were not examined by the agent, and the folders are untracked; the step tables and judge verdict are in the thread.
7. **Native cross-check is the host.** Everything ran on the installed native compiler; BSL has not been built with the bootstrap compiler and does not need to be (D5).

## Next, if the owner accepts

BSL.1 (strings and conversion, the first usable version): the table generator, a permanent BSL suite, build tooling with logical dataset names (D10), and the first modules. It opens only on a separate owner decision. No install, promotion, tape or release work follows from this record.

## Revision notes

- 2026-12-25 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure of BSL.0 (qualified) and the opening of BSL.1.
