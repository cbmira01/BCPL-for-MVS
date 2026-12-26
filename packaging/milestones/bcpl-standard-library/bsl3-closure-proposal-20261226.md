# BSL.3 — Closure proposal (sorting, searching and collections)

**Status** — **CLOSED (qualified) by the owner, 26 December 2026** (card answer "Close BSL.3 (qualified)" to the proposal below). The eleven qualifications stand. BSL.4 is not opened; it needs a separate owner decision.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; owner direction in the [BSL.3 opening record](bsl3-opening-20261226.md) (rules S1 to S10 confirmed by the owner)

## What was delivered

- Headers `BSLSORT` and `BSLCOLL`; sections `BSLSORT` (8 routines, G!362 to G!369: VECSORT, VECSORTD, VECSORTBY, VECISSORT, VECBSRCH, VECLOWER, VECUPPER, VECUNIQ) and `BSLCOLL` (19 routines, G!371 to G!389: XVNEW, XVFREE, XVPUSH, XVPOP, XVPEEK, XVGET, XVSET, XVSIZE, QNEW, QFREE, QPUT, QGET, QPEEK, QSIZE, LSTCONS, LSTFREE, LSTLEN, LSTNTH, LSTREV). Numbers recorded in the [registry](../../architecture/global-number-registry.md) before use. New result code `BSLNOMEM` (4).
- Thirteen test applications, 354 cases: `BSLTS1` to `BSLTS6` (158, sorting and searching), `BSLTC1` to `BSLTC4` (154, dynamic vector, queue, list and storage failure), `BSLTX1` and `BSLTX2` (37, cross-family) and `BSLTH3` (15, every BSL header together).
- Permanent suite **024 bsl-sorting-collections** (`bsl3-direct`, `bsl3-text`), `run-bsl3-build`, `run-bsl3-round-a`, `run-bsl3-round-b`, offline tests including a vector-bounds check.
- Owner decision of 26 December: a list node's layout is public (`L!0` element, `L!1` rest); XV and Q handles stay private (PR 162).

## Evidence (owner-reported from the bench; the agent did not see the raw reports)

| Gate | Result |
| --- | --- |
| Modules build on both compile paths and run | **Yes.** Round A at main 80759353: BSL3A JOB 2967 (95 steps) and BSL3B JOB 2968 (101 steps), every step RC 0000, all 13 programs compiled, linked and run, judge PASS with the counted case totals. |
| Storage-failure program | **Yes, inside the above.** `BSLTC4` (30 cases) passed on both paths: the over-limit requests, the exhaustion by `HOG`, the failed calls leaving the collections unchanged, and recovery after the storage was released. |
| Permanent suite registered and passing | **Yes.** Suite 024: 2 PASS, 0 FAIL, 0 SKIP, 0 BLOCKED (17 s). |
| Suites 011 to 023 once | **Yes.** 156 of 156 PASS (32 min 30 s). |
| Production, once, with device cases | **Yes.** 219 PASS, 1 expected SKIP (083), 0 FAIL, 0 BLOCKED, device cases 175 and 176 PASS (18 min 37 s). |
| Nothing installed or promoted | **Yes.** Private temporary datasets only. |

History kept: the first round A run (BSL3A JOB 2963, main 5e025ba4) ended with ABEND S0C4 in the fourth application. The cause, from source reading and not from a dump, was a test helper (`BIG(W)` in `ts4.bcpl`) that wrote 60 words into a 16-word area; it was a test fault, not a library fault, and the first three programs had run clean. It was fixed (PR 163), together with an offline vector-bounds check, `COND=EVEN` with at most seven tests, and a wrapper that judges the saved report after a nonzero job-summary RC. The rerun above is the first that passed; it is not counted as an uninterrupted pass. Measured sizes in the passing run: largest test sections `BSLTS1` and `BSLTS2` tree 5348 words (about 2.5 times headroom in the 13448-word workspace), `BSLSORT` 2661, `BSLCOLL` 3458.

## Qualifications to carry if accepted as CLOSED (qualified)

1. **Evidence is on the bench only.** Raw reports (`workarea/bsl3-build-vh19z3mb`, `workarea/bsl3-round-a-20261226T031936Z`, `workarea/bsl3-round-b-20261226T032058Z` and three folders under `workarea/project-regressions/`) are untracked and were not examined by the agent.
2. **Hand-derived expected values.** Expected results come from the header contracts, Python list arithmetic and hand calculation, and a Python model of the heapsort, bounds and queue ring; they are not from an independent BCPL implementation.
3. **Both ranges are full.** Any added routine needs a reserve number (G!420 to G!429, G!492 to G!499) or a new approved range.
4. **Sorting is not stable** and uses heapsort; `VECSORTBY` results with a comparison that has ties between different words are unspecified.
5. **List API is minimal.** Removing the head or stepping to the next node is done by the public node layout, not by routines; `LSTNTH` is O(n).
6. **Handles are unchecked.** A stale or doubly freed handle, or a null XV or Q handle, is not detected.
7. **Exhaustion test depends on this region.** `BSLTC4` takes all storage that `GETVEC` will give in a job-private run; it proved the failure paths on this bench, not on every region size or on MVS storage exhaustion by other means. Partial failure (descriptor allocated, data block refused) was not forced.
8. **The ABEND-tolerant run is not proven live.** `COND=EVEN` and the saved-report wrapper passed their offline tests, but no step ABENDed in the passing runs.
9. **Compiler workspace limit** (carried from BSL.2): large programs need to be split; the margins above are for this cohort only.
10. **Nothing is installed.** No installed-object verification, tape layout or distribution manifest entry; release work.
11. **MVS-only recipients** still write the section table by hand (carried from BSL.1). Computed global references were only grep-searched (carried from BSL.0).

## Next, if the owner accepts

BSL.4 (integration and acceptance, per D1) opens only on a separate owner decision with its own opening record. No installation, promotion, tape or release work is authorized by this proposal.

## Revision notes

- 2026-12-26 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-26 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure of BSL.3 (qualified).
