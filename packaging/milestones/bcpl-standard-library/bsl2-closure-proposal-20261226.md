# BSL.2 — Closure record (mathematics, bits and arrays)

**Status** — **CLOSED (qualified) by the owner, 26 December 2026** (card answer "Close BSL.2 (qualified)" to the proposal below). The seven qualifications stand. BSL.3 is not opened; it needs a separate owner decision.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; owner direction in the [BSL.2 opening record](bsl2-opening-20261225.md) (rules M1 to M10 confirmed by the owner)

## What was delivered

- Headers `BSLMATH` and `BSLARR`; library sections `BSLMATH` (16 routines, G!434 to G!449: IMIN, IMAX, ISIGN, ICLAMP, IGCD, ILCM, IPOW, ISQRT, UDIV, UREM, BITCOUNT, BITCLZ, BITROTL, BITROTR, BITSHL, BITSHR) and `BSLARR` (10 routines, G!391 to G!400: VECFILL, VECCOPY, VECCMP, VECFIND, VECCOUNT, VECREV, VECSWAP, VECSUM, VECMIN, VECMAX). Numbers assigned in the [registry](../../architecture/global-number-registry.md) before use; both ranges are full.
- Thirteen test applications: `BSLTM1` to `BSLTM5` (283 math and bit cases), `BSLTA1` to `BSLTA7` (101 array cases, with guard words around every vector) and `BSLTHDR` (19 cases proving that `LIBHDR` and all five BSL headers compile together, including their repeated `BSLOK`-style manifest constants).
- `check_bsl_names.py`, `run-bsl2-build`, `run-bsl2-round-a`, `run-bsl2-round-b`, offline tests, and permanent suite **023 bsl-math-arrays** (`bsl2-direct`, `bsl2-text`).

## Evidence (owner-reported from the bench; the agent did not see the raw reports)

| Gate | Result |
| --- | --- |
| Modules build on both compile paths and run | **Yes.** Round A at main fc48d817: BSL2A JOB 2368 (91 steps) and BSL2B JOB 2369 (95 steps), every step RC 0000, all 13 programs compiled, linked and run, judge PASS. |
| Permanent suite registered and passing | **Yes.** Suite 023: 2 PASS, 0 FAIL, 0 SKIP, 0 BLOCKED. |
| Suites 011 to 022 once | **Yes.** 154 of 154 PASS (32 min 37 s). This also covers BSL.1 qualification 1 (suites 011 to 021 re-run after PR 153). |
| Production, once, with device cases | **Yes.** 219 PASS, 1 expected SKIP (083), 0 FAIL, 0 BLOCKED, device cases 175 and 176 PASS (15 min 21 s). |
| Nothing installed or promoted | **Yes.** Private temporary datasets only. |

History kept: the first round A run (JOB 2364, main 14c6fe0a) failed with `Region too small` (compiler error 145) on the 283-case math program, the four library sections having compiled. The tests were split (PR 158) and the run above is the first that passed; it is not counted as an uninterrupted pass. The limit (a 13448-word compiler workspace, per section, shared by the parse tree and the translator) is recorded in the opening record. Measured sizes in the passing run: largest test section `BSLTA2` tree 4764 words (about 2.8 times headroom), largest library section `BSLSTR` 3429.

## Qualifications to carry if accepted as CLOSED (qualified)

1. **Evidence is on the bench only.** Raw reports (`workarea/bsl2-build-3txzjb6m`, `workarea/bsl2-round-a-20261225T201044Z`, `workarea/bsl2-round-b-20261225T231250Z` and three folders under `workarea/project-regressions/`) are untracked and were not examined by the agent.
2. **Hand-derived expected values.** Expected results come from the contract and hand arithmetic, with a Python transliteration of `BSLMATH` agreeing on all 283 math cases; they are not from an independent BCPL implementation.
3. **Both ranges are full.** Any added routine needs a reserve number (G!420 to G!429, G!492 to G!499) or a new approved range.
4. **Compiler workspace limit.** Large programs need to be split or built with the `P<n>` option; the margins above are for this cohort only.
5. **Nothing is installed.** No installed-object verification, tape layout or distribution manifest entry; release work.
6. **MVS-only recipients** still write the section table by hand (carried from BSL.1).
7. **Computed global references** were only grep-searched (carried from BSL.0).

## Next, if the owner accepts

BSL.3 (sorting and collections, per D1) opens only on a separate owner decision with its own opening record. No installation, promotion, tape or release work is authorized by this proposal.

## Revision notes

- 2026-12-26 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-26 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure of BSL.2 (qualified).
