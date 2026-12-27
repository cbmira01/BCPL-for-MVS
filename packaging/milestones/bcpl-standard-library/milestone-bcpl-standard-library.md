# Milestone BCPL Standard Library (BSL)

**Status** — **Proposed, not started** (14 December 2026). Nothing here is approved, opened or allocated. Opening requires separate owner approval (`AGENTS.md` section 3).

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-14; drafted at the owner's request on 14 December 2026. Owner approval: none yet.

**Basis** — The [BSL scope and module design discussion](../../architecture/bsl-scope-and-module-design-20261103.md) (3 November 2026), the [runtime and library nomenclature](../../architecture/runtime-and-library-nomenclature.md), the [post-Documentation-Refactoring direction](../../architecture/post-documentation-refactoring-development-direction-20261128.md) (which deferred Standard Libraries until after the native-running Cambridge Compiler) and the [Cambridge Compiler Bootstrap Restoration closure](../cambridge-compiler-bootstrap-restoration/milestone-formal-qualified-closure-20261213.md). Where this proposal and the 3 November note differ, the note's boundaries stand until the owner decides otherwise.

**Update (25 December 2026)** — NCC has since run, rebuilt itself and been installed. An [opening proposal](bsl-opening-proposal-20261225.md) supersedes this record's sequencing, dependency, development-host (D5) and march text, pending owner decisions D1 to D10. This record stays as the 14 December history.

**Sequencing note (14 December 2026)** — Owner direction: the [Native Cambridge Compiler milestone](../native-cambridge-compiler/milestone-native-cambridge-compiler.md) comes first, then BSL. D1 below remains open for whether BSL.0 design may run alongside.

## Objective

Provide a Cambridge-distributed, optional, reusable library of application facilities written predominantly in BCPL (strings, conversion, mathematics, arrays, sorting, collections), usable by native System/370 programs under MVS 3.8J. It is the "applications-oriented library" that ships with the native Cambridge Compiler. It is a project-developed addition, **not** part of the recovered historical Cambridge distribution, and is distinct from the historical Base Library (`BLIB`), the Core Runtime and the System Extensions.

## Environment placement and the tape rule

- **MR10 kit compiler:** unaffected. BSL is not an MR10 deliverable. MR10-local helpers remain tested examples, not a Standard Library.
- **Bootstrap toolchain (ICINT20G / RSTCOMP + CG370):** the **development and verification host** for BSL. It already produces native System/370 applications, so BSL can be built and tested without a running native compiler. It is repository-only and never goes on tape.
- **Native Cambridge Compiler:** the **release host**. Under the owner's tape rule of 13 December 2026, release tapes carry only the MR10 kit compiler and the native Cambridge compiler with its applications-oriented library. BSL therefore ships on tape alongside the native compiler, and is only releasable once that compiler is available. When the native compiler runs, BSL must also be shown to compile and link with it.

This milestone does not authorize tape or release production, which stay separately authorized.

## Dependencies

| Dependency | State | Effect |
| --- | --- | --- |
| Bootstrap toolchain producing native objects | Available (CBR closed, qualified) | Allows BSL.0 to BSL.4 to start before the native compiler runs |
| Native-running Cambridge Compiler (follow-on milestone, not opened) | Not started; CBRCOMP linked, never run | Gates BSL release inclusion and the final cross-check, not development |
| Library registration / global-vector mechanism | **Undecided** (see D3) | Gates module design; resolved in BSL.0 |
| Global Number Registry allocations | None for BSL; inherited G101–116 in the staged helper sources collide in the native namespace | Reconciliation required in BSL.0 |
| Regression suite separation ([discussion](../../architecture/regression-suite-separation-20261103.md)) | Proposed; many promoted suites now exist | BSL tests must report independently from bootstrap tests |
| Runtime Extensions BCEX/BCRG v1 | Accepted contract | Reference pattern only; not assumed suitable for BSL |

## First cohort

Per the 3 November note, a **possible** first cohort: Strings, Conversion, Mathematics, Arrays, Sorting and Collections. Later families (maps, calendar, text processing, random, checksums, bit operations beyond the basics, trees, parsing, encoding, statistics, formatting) are out of this milestone unless the owner adds them. Check `BLIB` and the MR10 helpers first to avoid needless duplication. Final selection is decision D2.

## Exclusions

- Floating-point and fixed/extended-precision numerics (floating point needs its own design; Decimal Arithmetic stays deferred and its G!202 reservation is untouched).
- Any change to the compiler, `BCPLMAIN`, `BCPLIO`, BLIB or historical libraries for convenience.
- Native compiler execution, self-compilation, release or tape production, historical-compatibility claims.
- Application delivery (for example the LittleD note); platform services (those are System Extensions); hosted MVS integration.
- Implicit EBCDIC/ASCII translation of binary data.

## Proposed marches

| March | Scope | Exit gate |
| --- | --- | --- |
| **BSL.0 — Contract and registration design** | Inventory BLIB, MR10 helpers and the staged `bootstrap-toolchain/library` sources; reconcile G101–116; decide the module registration mechanism, global allocations, string and memory contracts, error and ownership conventions, naming, headers and versioning; define the test matrix | Approved contract and Registry entries; open questions closed or recorded |
| **BSL.1 — Build, link and test infrastructure** | Header (`GET`) layout, candidate object namespace (`BOOT_DEVOBJ`, never promoted without approval), manifest-driven build, selective-link proof (for example strings without collections), independent BSL suite and reporting | A trivial module built, linked, run on the bench and reported by a separate suite; selective linkage demonstrated |
| **BSL.2 — Strings and conversion** | First modules per the contract | Normal, boundary, invalid and resource-path tests pass on MVS with JES evidence |
| **BSL.3 — Mathematics and arrays** | Integer math (power, gcd/lcm, integer square root, range utilities), array operations | As BSL.2, with explicit overflow and signedness tests |
| **BSL.4 — Sorting and collections** | Sorting and searching, lists, stacks, queues, expandable vectors | As BSL.2, plus cross-family interaction tests and storage-failure paths |
| **BSL.5 — Integration, documentation and acceptance** | Cross-family and selective-link regression, user documentation and the library manual, examples, clean rebuild from Git, distribution-manifest proposal for the native compiler's payload, native-compiler cross-check if available | Owner acceptance; qualifications recorded; payload inclusion remains a separate release decision |

Counts and cohort are proposals; BSL.0 may split or merge marches with owner approval.

## Acceptance and regression plan

- Independent expected results for every public routine, with boundary, negative and resource-failure cases. Expected values must not be derived from the implementation under test.
- Acceptance is **actual System/370 native execution** under MVS 3.8J through the project compiler, assembler, IEWL and JES, with job identity, step return codes, assembler severity and linkage evidence recorded.
- BSL runs as its own permanent suite or suites, run with the existing coordinator, and reported separately from bootstrap and extension suites. Existing accepted suites must stay green; no re-running of accepted expensive panels without cause.
- Offline checks (source review, header and manifest checks, unit tests) run in CI where they already can.
- Candidate objects stay in development namespaces. Installation or promotion is a separate owner approval after closure.
- Release inclusion requires the native Cambridge Compiler, a clean-target tape install and the distribution manifest process; none of that is part of this milestone's acceptance.

## Decisions for the owner

| ID | Decision | Recommendation |
| --- | --- | --- |
| D1 | **Sequencing:** start BSL development on the bootstrap toolchain before the native-compiler milestone, start it after, or run it in parallel? | Open BSL.0 (design only) first. It needs no native compiler and settles the registration and global questions the native compiler milestone also touches. Defer BSL.2 onward until you choose. |
| D2 | **First cohort:** confirm Strings, Conversion, Mathematics, Arrays, Sorting, Collections, or change it. | Confirm, but start BSL.2 with strings and conversion only. |
| D3 | **Registration mechanism:** per-module global slots, one dispatcher with opcodes (as BCEX/BCRG), or link-time import in the compiled-object trailer. | Decide in BSL.0 after inspecting real generated objects and IEWL behavior. Do not presume the System Extension dispatcher ABI. |
| D4 | **Global numbers:** how many public globals BSL may consume, which range, and how the inherited G101–116 collisions are resolved. | Measure capacity in BSL.0 and propose a range; no allocation without your approval. |
| D5 | **Development host:** accept the bootstrap toolchain as the BSL development and verification host, with a native-compiler cross-check when available. | Accept. |
| D6 | **Strings:** historical length-prefixed strings only, or also a longer dynamic string type. | Length-prefixed only for this milestone. |
| D7 | **Test separation:** do the suite-manifest and reporting separation as part of BSL.1. | Yes, scoped to BSL reporting, with native parity evidence. |
| D8 | **Naming:** milestone title "BCPL Standard Library", march prefix `BSL.n`, directory `packaging/milestones/bcpl-standard-library/`. | Accept, or give names. |
| D9 | **Duplication policy:** a BSL routine may wrap or alias a BLIB routine rather than reimplement it. | Prefer reuse. BSL never renames or replaces BLIB. |

## Revision notes

- 2026-12-14 — Claude Code (Claude Sonnet 5.5): initial proposal.
- 2026-12-14 — Claude Code (Claude Sonnet 5.5): sequencing note (Native Cambridge Compiler first).
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): pointer to the opening proposal; text above left as the 14 December record.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): the owner closed BSL.4 and the BSL milestone (qualified) on 27 December 2026; see [bsl4-closure-proposal-20261227.md](bsl4-closure-proposal-20261227.md). The Status line above is the original proposal text and is not rewritten.
