# BSL.2 — Mathematics, bit operations and arrays: opening record

**Status** — **OPENED by the owner, 25 December 2026** ("Open BSL2"). **Rules M1 to M10 CONFIRMED by the owner as recommended** (decision card, 25 December 2026). Offline implementation is in progress or complete (see the pull request and the status record); **no bench run, install, promotion, tape or release work is authorized** until the owner approves it.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction recorded above

BSL.1 is [CLOSED (qualified)](bsl1-closure-proposal-20261225.md). Governing records: [opening proposal](bsl-opening-proposal-20261225.md) (D1 to D10, approved), [inventory and contract draft](bsl0-inventory-and-contract-draft-20261225.md), the [BSL.1 rules R1 to R10](bsl1-opening-20261225.md) (which carry over unless a rule below says otherwise) and the registry's [family ranges](../../architecture/global-number-registry.md): **mathematics and bit basics G!434 to G!449 (16), arrays G!391 to G!400 (10)**.

## Scope

Two modules: **mathematics and bits** (section `BSLMATH`, 16 routines) and **arrays** (section `BSLARR`, 10 routines), with headers, manifest entries, test applications, a permanent suite and a build that uses the installed native compiler only (D5). Sorting and collections stay in BSL.3.

## Facts found while preparing this record

- **`ABS` cannot be a library routine.** The Cambridge compiler's lexer reserves `ABS` as an operator (also `FLOAT`, `FIX`, `LSHIFT`, `RSHIFT`, `REM`, `EQV`, `NEQV`, `LOGAND`, `LOGOR`, `LV`, `RV`, `SLCT`, among others; `native-cambridge-compiler/members/lex`). The staged `integer-utils` `ABS` would not compile as a routine name. No `ABS` routine is proposed.
- **Names in the cohort that are not in LIBHDR or BLIB:** none of the proposed names appears in `LIBHDR` (G!1 to G!99) or in a registry row. `MIN` and `MAX` are, however, local variable names in the compiler's own sources (`CGB`), and `MIN`, `MAX`, `SIGN`, `GCD`, `IPOW`, `VECCOPY`, `MEMCPY` exist in the staged and MR10 helper sources with different contracts. Those helpers are never linked into BSL applications, but the overlap is why unprefixed `MIN` and `MAX` are not recommended (M1).
- **Already in BLIB, not duplicated (D9):** `MULDIV` (G!90), `RANDOM` (G!89), `MOVEBYTES` (G!99).
- **BCPL has these operators already** (`&`, `\/`, `NEQV`, `EQV`, `<<`, `>>`, `REM`, `/`, signed). The library therefore offers only what the language lacks: unsigned division, safe shifts, rotations, counts, overflow-aware arithmetic.

## Proposed routines

Mathematics (10): `IMIN`, `IMAX`, `ISIGN`, `ICLAMP`, `IGCD`, `ILCM`, `IPOW`, `ISQRT`, `UDIV`, `UREM` (G!434 to G!443).
Bits (6): `BITCOUNT`, `BITCLZ`, `BITROTL`, `BITROTR`, `BITSHL`, `BITSHR` (G!444 to G!449).
Arrays (10): `VECFILL`, `VECCOPY`, `VECCMP`, `VECFIND`, `VECCOUNT`, `VECREV`, `VECSWAP`, `VECSUM`, `VECMIN`, `VECMAX` (G!391 to G!400).

**Spare numbers: none.** Both ranges are filled exactly, as in BSL.1. Anything added later needs a reserve number (G!420 to G!429, G!492 to G!499) or a new approved range. If the owner would rather keep headroom, the cheapest trims are `ISIGN` and `ICLAMP` (one-line expressions), which free two math numbers; see M2.

## Rules for the owner to confirm (M1 to M10), each with a recommendation

| ID | Rule | Recommendation |
| --- | --- | --- |
| M1 | **Names.** Uppercase, at most 11 characters. Integer routines take an `I` prefix (`IMIN`, `IGCD`, ...), unsigned division `UDIV`/`UREM`, bit routines a `BIT` prefix, array routines a `VEC` prefix. No `ABS`. A new offline check (`tools/checks`, unit-tested) rejects an export name that is a language reserved word, a `LIBHDR` global, a name already declared in another module, or one that collides with a global declaration found by the scan. Section names `BSLMATH` and `BSLARR`, headers `BSLMATH` and `BSLARR` (members at most 8 characters; 7 characters is the longest tested so far, so the check also builds a section of that length). No `HERC02` or bench names (D10). | Accept. The prefixes make `MIN`/`MAX`-style clashes impossible with the compiler's and helpers' names. The alternative is the conventional unprefixed `MIN`, `MAX`, `GCD`, `POW`, which is shorter but exactly the clash risk the coordinator raised. |
| M2 | **Cohort.** The 16 and 10 routines above, no more. | Accept. The owner may swap or drop names at this point. Dropping `ISIGN` and `ICLAMP` would leave two math numbers (G!442, G!443) unused for later routines; the recommendation keeps them in, so no number is spare. |
| M3 | **Words and signedness.** 32-bit words. `I*` routines are signed, `UDIV`, `UREM` and all `BIT*` routines treat the word as unsigned. Division by zero returns 0 and sets `RESULT2` to `BSLINVAL`; no routine STOPs or aborts. | Accept. |
| M4 | **Overflow.** Routines that can overflow report it instead of wrapping: `IPOW`, `ILCM`, `IGCD` (only for the 2^31 case) set `RESULT2` to `BSLOVFL` (3) and return 0. `VECSUM` wraps modulo 2^32 and says so (summing is commonly used with intentional wrap, and a range check would cost a pass). Success sets `RESULT2` to `BSLOK`. | Accept. Matches R6 for parsers. The alternative is wrap everywhere, which is silent. |
| M5 | **Error codes and repeated constants.** `BSLMATH` and `BSLARR` declare `BSLOK=0; BSLINVAL=2; BSLOVFL=3` (same names and values as `BSLCVT`; `BSLSTR` and `BSLCVT` already share the scheme). **The compiler has no conditional compilation** (no `$<TAG` in `members/lex`), so a guard is not possible. It does not need one: the translator's MANIFEST case (`members/trna`, `TRNBLOCKBODY`) adds each name with `ADDNAME` and runs no duplicate check (`CHECKDISTINCT`, error 142 "Name declared twice", is called only for `LET` parameters and labels), so the same MANIFEST names declared again are accepted, the later declaration shadowing the earlier. This is source reading, not a measured result. It is proved on the bench by a header-compatibility case: one test program includes `LIBHDR`, `BSLCHR`, `BSLSTR`, `BSLCVT`, `BSLMATH` and `BSLARR` together, calls one routine from each section and checks `BSLOK` at runtime; it is part of suite 023 and also checked offline for duplicate constants with differing values. If the bench shows an error, the fallback is one shared constants header (`BSLCONST`) included by the others. | Accept. |
| M6 | **Definitions.** `IGCD` returns the non-negative greatest common divisor, `IGCD(0,0)=0`; `ILCM` the non-negative least common multiple, 0 if either argument is 0; `IPOW(B,E)` for `E >= 0` only (`E < 0` is `BSLINVAL`, `IPOW(0,0)=1`); `ISQRT(N)` the floor of the square root for `N >= 0` (`N < 0` is `BSLINVAL`); `ICLAMP(N,LO,HI)` with `LO > HI` returns `N` unchanged and sets `BSLINVAL`; `UDIV`/`UREM` truncate; `BITCOUNT` is the number of one bits; `BITCLZ` the number of leading zero bits (32 for 0); `BITSHL`/`BITSHR` are logical shifts that return 0 for a count of 32 or more and for a negative count set `BSLINVAL` and return the word unchanged (`<<`/`>>` behavior at 32 or more is not relied on); `BITROTL`/`BITROTR` rotate by the count modulo 32. | Accept. Each is a documented total function, tested at boundaries (`MININT`, `MAXINT`, 0, -1, 4294967295). |
| M7 | **Arrays.** A vector is the BCPL word vector `V!0 .. V!(N-1)` with an element count `N`; `N = 0` is legal and a no-op, `N < 0` sets `BSLINVAL` and does nothing. Routines never allocate and never write outside `V!0 .. V!(N-1)`. `VECCOPY(DST, SRC, N)` is overlap-safe (copies forward or backward as needed). `VECCMP(A, B, N)` returns -1, 0 or 1 at the first unequal pair, comparing signed. `VECFIND(V, N, X)` and `VECMIN`/`VECMAX` return the index of the first match (`VECFIND`) or the first minimum or maximum, or -1 when `N` is 0 or nothing matches. `VECSUM` is the wrapping sum. | Accept. The staged `VECCOPY` is forward-only; overlap safety is the case that matters. |
| M8 | **Headers and registry.** Headers `bcpl-standard-library/include/bslmath` and `bslarr`, GET after `LIBHDR`, declaring globals and constants, no code. Routine numbers are assigned in the order listed above and recorded in the registry **before** a header uses them. Module manifest `modules.yaml` gains two entries (status `candidate`). | Accept. |
| M9 | **Tests and runner.** New permanent suite **023 bsl-math-arrays** (YAML-registered, `bsl-direct` and `bsl-text` like 022), one test application per module, expected values from independent arithmetic. Every case has a literal case id so the counted total equals the executed total (the BSL.1 lesson). The suite includes the header-compatibility case from M5. Before any job runs, an offline check builds the judge's expected markers from the real generated job deck, not from synthetic reports, and fails if a label the judge looks for is never written by a step (the other BSL.1 first-run fault). | Accept. |
| M10 | **No installed objects.** As R10: modules are built inside each job in temporary datasets; nothing goes to CAMB_OBJ, CAMB_LOAD or BOOT_OBJ. | Accept. |

## Plan

1. **Offline, agent (one PR after the owner confirms M1 to M10):** headers, the two modules, the name check, test applications and expected-value files, the registry rows (first), manifest entries, the suite registration, judge-against-real-deck check, unit tests. Nothing runs on MVS.
2. **Bench round A (one script, one Y):** build both modules and test applications with the native compiler, link with generated tables, run, judge.
3. **Bench round B (one script):** suite 023; **suites 011 to 021 once** (BSL.1 qualification 1: PR 153 changed `ncc3_registry`, `registry_adapters` and `run-promoted-suite` and those suites have not run since); suite 022 again; the production selection once as the no-regression check.
4. **Closure proposal** for the owner. BSL.3 opens only on a separate yes.

## Compiler workspace limit found in round A (25 December 2026)

First round A run (owner-reported, main 14c6fe0a, BSL2A JOB 2364): the four library sections compiled with every step RC 0, but the math test program (one section, 283 cases, 356 lines) stopped the compiler: `Section "BSLTMATH"`, `Tree size 11248`, `Error near line 283:  Region too small`, `COMPILATION ABORTED`, step RC 8; every later step was bypassed. Not a JCL `REGION` problem.

What the message tests (compiler source, `native-cambridge-compiler/members/bcpl`, `trnb` `CHECKWORKSPACE`, `trna` case 145): the compiler's working storage is its stack, `Stacksize = 16448` words on the native compiler, less a free-stack reserve of 3000 words by default (first-phase `P<n>` option), so **WORKSPACESIZE = 13448 words** (the compiler refuses a workspace below 5000, NCC.1 workspace evidence). The syntax phase builds the parse tree there first (11248 words for the failed program, about 2.3 words per source token); the translator then needs the rest for its name table and the OCODE buffer, and stops with error 145 when the slack reaches zero. So **the tree plus the translator's own use must fit in 13448 words**, per section. BSL.1's programs (the largest, `tcvt.bcpl`, 3909 tokens) and every BSL library section compiled. The knob is the `P<n>` option or a smaller source; this march does not change the reserve (the CBR record on `P2000` warns it is an experiment, not a stack-sizing policy). Anyone writing large programs for the native compiler meets the same limit.

Response (offline, awaiting a second round A run): the tests are split into 13 small programs (`BSLTM1` to `BSLTM5`, `BSLTA1` to `BSLTA7`, `BSLTHDR`), each under 55 percent of the size of `tcvt.bcpl` by a token count, and a unit test enforces that for every BSL.2 test program and library section. The token count is a crude proxy; round A now prints `Section`, `Tree size` and `OCODE size` for every compile, so the next run gives measured margins. The build also isolates each test program, so one failing compile no longer bypasses the others, and a failed job prints the compiler's messages.

## Authorization state

Authorized: this record, the rules text and, since the owner confirmed M1 to M10, the modules, headers, registry assignments, tests and tool code of the plan's step 1. **Not authorized yet:** bench runs (rounds A and B each need the owner's Y at the bench), installs, promotion, tape or release work.

## Revision notes

- 2026-12-25 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): recorded the owner's confirmation of M1 to M10 (all as recommended) and the resulting authorization state.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): recorded the round A compiler workspace limit (error 145) and the split of the tests into 13 programs.
