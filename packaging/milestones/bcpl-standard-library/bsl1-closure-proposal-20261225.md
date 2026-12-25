# BSL.1 — Closure record (strings and conversion)

**Status** — **CLOSED (qualified) by the owner, 25 December 2026** (card answer "Close BSL.1 (qualified)" to the proposal below). The eight qualifications stand. BSL.2 is not opened; it needs a separate owner decision.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction in the [BSL.1 opening record](bsl1-opening-20261225.md) (rules R1 to R10 confirmed by the owner)

## What was delivered

- Headers `BSLCHR`, `BSLSTR`, `BSLCVT` and library sections `BSLSTR` (12 routines, G!338 to G!349) and `BSLCVT` (8 routines, G!312 to G!319), under `bcpl-standard-library/`; numbers assigned in the [registry](../../architecture/global-number-registry.md) before use.
- Two test applications: 132 string cases and 130 conversion cases, expected values taken from the contract and hand arithmetic (EBCDIC letter-run gaps, MININT, unsigned maxima, overflow boundaries, capacity edges with destination-unchanged checks, round trips).
- `tools/checks/bsl_table.py` (section address table generator, host tool, R8), `run-bsl1-build`, `run-bsl1-round-a`, `run-bsl1-round-b`, offline tests, and permanent suite **022 bsl-strings-conversion** (`bsl-direct`, `bsl-text`).

## Evidence (owner-reported from the bench; the agent did not see the raw reports)

| Gate (opening record) | Result |
| --- | --- |
| Modules build on both compile paths and run | **Yes.** BSL1A JOB 1919 (21 steps) and BSL1B JOB 1920 (23 steps), every step RC 0000, main 94f6c67d. The judge requires each application's pass line exactly once with the counted case total and no `BSL1 FAIL` line. |
| Permanent suite registered and passing | **Yes.** Suite 022: 2 PASS, 0 FAIL, 0 SKIP, 0 BLOCKED, main 87a0fff7. |
| Production selection, once | **Yes.** With device cases: 219 PASS, 1 expected SKIP (083), 0 FAIL, 0 BLOCKED of 220, RC 0, 13 min 37 s. |
| Nothing installed or promoted | **Yes.** Private temporary datasets only. |

History kept: JOB 1915 (first run) built, linked and ran with every step RC 0000 but was judged FAIL because of a marker-label error in the judge, fixed in PR 152 before the passing runs; it is not counted as an uninterrupted pass.

## Qualifications to carry if accepted as CLOSED (qualified)

1. **Shared runner changes were not re-proved by the older suites.** PR 153 changed `ncc3_registry.py`, `registry_adapters.py` and `run-promoted-suite` (including the inline-data rule in the JCL check). The registry and unit tests pass offline, but suites 011 to 021 were not run on the bench after the change. A promoted and NCC selection run at the next gate would close this.
2. **Evidence is on the bench only.** Raw job reports (`workarea/bsl1-build-5mbc_8be`, `workarea/project-regressions/20261225T151947Z-7880-v0fhbn_g` and `...T152003Z-8014-y00e9ni9`) are untracked and were not examined by the agent.
3. **Member-name length** is untested beyond six characters (`BSLSTR`, `BSLCVT`).
4. **The first cohort fills both ranges.** Any added routine needs a reserve number (G!420 to G!429, G!492 to G!499) or a new approved range; the registry, not the code, decides.
5. **MVS-only recipients** write the section table by hand; the worked example for the library manual is not written, and the generator is a host tool (R8). Release work.
6. **Nothing is installed.** There is no installed-object verification, no tape layout and no distribution manifest entry for BSL; these are release-milestone work.
7. **Computed global references** were only grep-searched (qualification carried from BSL.0); duplicate numbers are still rejected at startup (RC 16).
8. **EBCDIC coverage** is CP037 character codes in the tests; behavior under another code page is not claimed.

## Next, if the owner accepts

BSL.2 as in D1: mathematics, bits and arrays, with its own opening record and owner confirmation of its rules before any module. It opens only on a separate owner decision. No installation, promotion, tape or release work is authorized by this proposal.

## Revision notes

- 2026-12-25 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure of BSL.1 (qualified).
