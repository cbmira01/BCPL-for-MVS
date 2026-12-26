# BSL.3 — Sorting, searching and collections: opening record

**Status** — **OPENED by the owner, 26 December 2026** ("Proceed BSL3"). **Rules S1 to S10 CONFIRMED by the owner as recommended** (decision card, 26 December 2026). Offline implementation is in progress or complete (see the pull request and the status record); **no bench run, install, promotion, tape or release work is authorized** until the owner approves it.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; owner direction recorded above

BSL.2 is [CLOSED (qualified)](bsl2-closure-proposal-20261226.md). Governing records: [opening proposal](bsl-opening-proposal-20261225.md) (D1 to D10, approved; BSL.3 row: "sorting and searching, lists, stacks, queues, expandable vectors; as BSL.1, plus cross-family and storage-failure paths"), the [BSL.1 rules R1 to R10](bsl1-opening-20261225.md) and [BSL.2 rules M1 to M10](bsl2-opening-20261225.md), which carry over unless a rule below says otherwise, and the registry's [family ranges](../../architecture/global-number-registry.md): **sorting and searching G!362 to G!369 (8), collections G!371 to G!389 (19)**. Reserve G!420 to G!429 and G!492 to G!499 is untouched.

## Scope

Two modules: **sorting and searching** (section `BSLSORT`, 8 routines) and **collections** (section `BSLCOLL`, 19 routines), with headers, manifest entries, small test applications, a permanent suite and a build that uses the installed native compiler only (D5). Collections are the first BSL modules that **allocate storage**, so ownership, freeing and `GETVEC` failure get explicit rules (S4 to S6).

## Facts that shape the rules

- **Workspace.** The compiler holds the parse tree plus translator tables in 13448 words per section (BSL.2 round A, error 145). A 27-routine collections module in one section would be the largest BSL source so far, and test programs must stay small. Rule S9 splits the work into several sections if the token-count check says so; the module can still be one logical family.
- **Numbers are exactly sufficient, not generous.** The proposal below fills 8 of 8 sorting numbers and 19 of 19 collection numbers, as BSL.1 and BSL.2 did. Anything extra needs the reserve or a new range.
- **No stack or queue exists in BLIB.** `GETVEC` (G!87) and `FREEVEC` (G!88) are the only allocation routines. `GETVEC` returns 0 when storage is exhausted (to be confirmed on the bench by the storage-failure cases, S6).
- **A function value can be passed as an argument** in BCPL, so a caller-supplied comparison routine needs no language extension; the case that matters is a comparison routine that is itself a library routine and a section-local one.

## Proposed routines

Sorting and searching (8, G!362 to G!369): `VECSORT` (ascending, signed), `VECSORTD` (descending), `VECSORTBY` (caller comparison), `VECISSORT` (is it sorted), `VECBSRCH` (binary search, exact match), `VECLOWER` (lower bound), `VECUPPER` (upper bound), `VECUNIQ` (drop adjacent duplicates of a sorted vector, return the new count).

Collections (19, G!371 to G!389):
- Dynamic vector, which is also the stack (8): `XVNEW`, `XVFREE`, `XVPUSH`, `XVPOP`, `XVPEEK`, `XVGET`, `XVSET`, `XVSIZE`.
- Queue, a ring buffer that grows when full (6): `QNEW`, `QFREE`, `QPUT`, `QGET`, `QPEEK`, `QSIZE`.
- Singly linked list of word values (5): `LSTCONS`, `LSTFREE`, `LSTLEN`, `LSTNTH`, `LSTREV`.

A stack is a dynamic vector used with `XVPUSH` and `XVPOP`; the header says so and the tests cover it, so there is no separate `STK*` family (that would take six more numbers, which do not exist).

## Rules S1 to S10 (confirmed), each with its recommendation

| ID | Rule | Recommendation |
| --- | --- | --- |
| S1 | **Names and checks.** Uppercase, at most 11 characters, as M1. Prefixes `VEC` (array-shaped, continuing BSL.2), `XV` (dynamic vector), `Q` (queue), `LST` (list). The name check from BSL.2 (`check_bsl_names.py`) runs on both new sections; `Q` is short, so it must also pass the scan against compiler and helper globals. Sections `BSLSORT` and `BSLCOLL` (or the split names of S9), headers `BSLSORT` and `BSLCOLL`, no `HERC02` or bench names (D10). | Accept. |
| S2 | **Cohort.** The 8 and 19 routines above, no more. Stacks come from the dynamic vector. The owner may swap or drop names now; dropping frees numbers inside the ranges, nothing else changes. | Accept. Alternatives: replace `LST*` with `STK*` if lists matter less than a named stack (the owner's call; the numbers fit either way, not both). |
| S3 | **Element type.** Every element is one 32-bit word, interpreted by the caller (integer or pointer). The library never looks inside an element, never frees one, and never copies what it points to. | Accept. This is what BCPL programs need and keeps ownership simple. |
| S4 | **Ownership.** `XVNEW`, `QNEW` and `LSTCONS` allocate with `GETVEC`; the matching `*FREE` releases everything the library allocated (for a list, every node from the given one onwards) and nothing the caller owns. A handle is an opaque word; its layout is private and not a contract. **Owner decision, 26 December 2026: a list node's layout is public** (`L!0` the element, `L!1` the rest of the list, 0 at the end), so a program can walk or drop nodes without new routines; no code and no global number changes. XV and Q handles stay private. A node removed by hand is released with `FREEVEC`, and `LSTFREE` on a node releases every node after it. After `*FREE` the handle is invalid; the library does not detect a double free or a stale handle (documented, not tested as a negative). | Accept. Matches the BSL.1 rule that allocating routines say so and the caller frees (D6). |
| S5 | **Growth.** `XVPUSH` doubles capacity (copy, then free the old block); `QPUT` doubles the ring. Initial capacity comes from the `*NEW` argument, 0 means a default of 8. The handle stays the same word across growth (an indirection through a fixed descriptor) so callers hold one value. | Accept. The alternative, returning a new handle from every push, is easy to misuse. |
| S6 | **Storage failure.** If `GETVEC` returns 0, the routine returns the failure value (0 for a handle or FALSE) with `RESULT2 = BSLNOMEM` (4, new, declared with the other codes in both headers); **the collection is left exactly as before** (a failed push leaves size and contents unchanged, a failed `LSTCONS` does not touch the list). No routine STOPs. Tests: a request far beyond the heap (`XVNEW` with a capacity of millions of words), and a push that must grow after the test has taken all but a small reserve, then frees it and retries, so success after recovery is shown. Heap size on the bench is not yet known; if a deterministic exhaustion cannot be set up, the case is recorded as a qualification, not skipped silently. | Accept. Exhaustion tests are the point of this march. |
| S7 | **Empty and invalid.** Pop, peek or get on an empty collection returns 0 with `RESULT2 = BSLEMPTY` (1, as in R6), an index outside `0 .. size-1` returns 0 with `BSLINVAL` (2), success sets `BSLOK`. Because 0 is also a valid element value, callers distinguish by `RESULT2`; the header says so. `N = 0` is legal for sorting and searching, `N < 0` is `BSLINVAL`. | Accept. Same scheme as the earlier modules. |
| S8 | **Sorting definition.** `VECSORT`, `VECSORTD` and `VECSORTBY` sort in place with no allocation (heapsort); **not stable**. `VECSORTBY(V, N, CMP)` calls `CMP(A, B)` returning negative, zero or positive for the words `A` and `B`; the routine never calls `CMP` with an index. Searches (`VECBSRCH`, `VECLOWER`, `VECUPPER`) require an ascending, signed-sorted vector and return an index, or -1 for no match (`VECBSRCH`), or the insertion point (`VECLOWER`, `VECUPPER`). `VECUNIQ` compacts in place. Guard-word tests as in BSL.2. | Accept. A stable merge sort needs `N` words of work space, which brings a failure path into a routine that otherwise has none. |
| S9 | **Compiler workspace.** Test programs stay under the BSL.2 limit (55 percent of `tcvt.bcpl` by token count; the offline check from BSL.2 is reused). If `BSLCOLL` exceeds the same proxy it is split into several sections (for example `BSLXV`, `BSLQUE`, `BSLLST`) whose exports are still the registered family range; the split costs one more table entry per section, nothing else. | Accept. |
| S10 | **Tests, suite, install.** New permanent suite **024 bsl-sorting-collections** (`bsl3-direct`, `bsl3-text`, YAML-registered), cases with literal ids, guard words, expected values from independent arithmetic, and **cross-family cases**: sort a vector filled by the conversion routines and compare with `VECCMP`, push parsed numbers on an `XV` and format them with `BSLCVT`, a queue of strings built with `BSLSTR`, a header-compatibility program for `LIBHDR` plus all seven BSL headers. The judge-against-real-deck check from BSL.2 runs before any job. One consolidated round A script and one round B (suite 024, suites 011 to 023 once, production once), as in BSL.2. No installed objects (R10). | Accept. |

## Plan

1. **Offline, agent (one PR, after the owner confirmed S1 to S10):** registry rows first, headers, the modules, manifest entries, tests, suite 024, round A and B scripts, offline checks and unit tests.
2. **Bench round A (one script, one Y).**
3. **Bench round B (one script).**
4. **Closure proposal.** BSL.4 (integration and acceptance) opens only on a separate yes.

## Authorization state

Authorized: this record and, since the owner confirmed S1 to S10, the modules, headers, registry assignments, tests and tool code of the plan's step 1. **Not authorized yet:** bench runs (rounds A and B each need the owner's Y at the bench), installs, promotion, tape or release work. The cleanup milestone the owner plans for after BSL is not part of this march.

## Revision notes

- 2026-12-26 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-26 — Claude Code (Claude Sonnet 5.5): recorded the owner's decision that the list node layout is public (S4, lists only).
- 2026-12-26 — Claude Code (Claude Sonnet 5.5): recorded the owner's confirmation of S1 to S10 (all as recommended) and the resulting authorization state.
