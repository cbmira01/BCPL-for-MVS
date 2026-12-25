# BSL — Opening proposal and decisions D1 to D10

**Status** — **D1 to D10 APPROVED and BSL.0 OPENED by the owner, 25 December 2026** (see "Owner approval" below). The BSL milestone is open; only BSL.0 is open. Each later march opening, each bench run, each global allocation and each install needs the owner's own separate approval (`AGENTS.md` section 3).

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction ("proceed BSL", 25 December 2026) recorded here. Owner approval: none yet.

Supersedes the sequencing note, dependency table, development-host decision (D5) and march table of the [14 December proposal](milestone-bcpl-standard-library.md), which that record keeps as history. Basis: [BSL scope and module design](../../architecture/bsl-scope-and-module-design-20261103.md) (its boundaries stand), [nomenclature](../../architecture/runtime-and-library-nomenclature.md), [Global Number Registry](../../architecture/global-number-registry.md), and the NCC record up to the [NCC.5 closure proposal](../native-cambridge-compiler/ncc5-closure-proposal-20261225.md).

## What changed since 14 December

| Then | Now (main 9e315ef2) | Effect on BSL |
| --- | --- | --- |
| Native compiler "linked, never run" | Runs, rebuilds itself (NCC.4 fixed point), and is installed as `CAMB_LOAD(CBRCOMP)`; routine build jobs need no bootstrap compiler (NCC.5, suite 021) | The release host is also a practical development host. D5 changes. |
| Library registration "undecided" | NCC.1 proved separately compiled sections registering their exports from the object trailer, with duplicate and malformed cases rejected | D3 can be recommended on evidence, not left open. |
| Test separation "proposed" | RTR closed: YAML registry, coordinator, 21 suites | D7 shrinks to adding suites. |
| Release milestone not in view | Owner's tape rule: tapes carry only the MR10 kit compiler and the native compiler with its library. No publicity until BSL has a useful first version | The first useful version must come early; site-independence matters. |

Open pull requests and in-flight rows were checked before writing: none.

## Owner approval (25 December 2026)

The owner said "proceed BSL" and was shown all ten decisions with recommendations in this record and in the project chat. The owner then chose option B on the D4 decision card, whose text said D1 to D3 and D5 to D10 stand as recommended and offered a "change another decision" option; the project chat had stated that choosing an approach accepts the other nine decisions and lets BSL.0 open. The owner did not change any of them. This record reads that as approval of D1 to D10 as recommended (D4 as option B) and of opening BSL.0. **Not approved:** any global-number allocation (the owner approves the exact list), bench or JES work, installation, promotion, later marches, release or tape work.

## Recommended marches (replaces the 14 December table)

The aim is a **usable first version early**, then breadth. Infrastructure is folded into the first marches instead of standing alone.

| March | Scope | Exit gate |
| --- | --- | --- |
| **BSL.0 — Contract and spike** | Inventory BLIB, the MR10 helpers and the staged `bootstrap-toolchain/library` sources; decide registration, global range, string and memory contracts, error and ownership rules, naming, header layout and versioning (YAML module manifest); a **spike**: one trivial module compiled with the native compiler, linked, run on the bench, with selective-link and collision cases | Approved contract and Registry entries; spike PASS with JES evidence; open questions closed or recorded |
| **BSL.1 — Strings and conversion (first usable version)** | Build/test infrastructure (manifest-driven build, `GET` headers, candidate namespaces, a permanent BSL suite) and the first modules: strings, integer parse/format | Normal, boundary, invalid and resource-path tests pass on MVS; suite reports separately. Candidate "BSL 0.1" content |
| **BSL.2 — Mathematics, bit operations, arrays** | Integer math, bit basics, array operations | As BSL.1, plus explicit overflow and signedness cases |
| **BSL.3 — Sorting and collections** | Sorting and searching, lists, stacks, queues, expandable vectors | As BSL.1, plus cross-family and storage-failure paths |
| **BSL.4 — Integration and acceptance** | Cross-family and selective-link regression, library manual and examples, clean rebuild from Git, distribution-manifest proposal for the library payload | Owner acceptance; qualifications recorded; release inclusion stays a separate decision |

Marches may be split or merged with owner approval. No march opens without the owner's yes.

## Decisions D1 to D10

One reply can settle all of them: "approve all as recommended", or list the numbers to change.

| ID | Decision | Recommendation | Why |
| --- | --- | --- | --- |
| D1 | **Sequencing.** NCC is done; start BSL now. Open BSL.0 (design plus one spike) first, then go in the order above. | Accept the marches above. | BSL.0 needs no new compiler work, and the early usable cut (BSL.1) serves the plan not to publicize before a library exists. |
| D2 | **First cohort.** Strings, conversion, mathematics (with basic bit operations), arrays, sorting, collections. Maps, calendar, random, checksums, text processing and the rest stay out. | Confirm. Ship strings and conversion first (BSL.1). | These are what application programs need first and BLIB lacks. BSL.0 checks BLIB first so nothing is duplicated. |
| D3 | **Registration.** Each module is a separately compiled section whose exports are public globals registered from its trailer (the mechanism NCC.1 proved). No dispatcher. Source-only `GET` includes stay a fallback for tiny helpers. | Accept, subject to the BSL.0 spike confirming selective linking and collision rejection. | A dispatcher (BCEX/BCRG style) suits assembler services, not hundreds of small BCPL routines, and costs a call hop each. The spike answers the one open risk. |
| D4 | **Global numbers.** BSL numbers come from the [Global Number Registry](../../architecture/global-number-registry.md) under its "Allocation control" rules: each is recorded there, with owner and status, before any header or code publishes it. The previous candidate block G!204 to G!288 is **withdrawn**: see "D4 rework" below. Choose among options A to D there. | **Option B**: strictly free numbers only, grouped by family, not necessarily contiguous. BSL.0 verifies them against computed references and proposes the exact list; no allocation until you approve it. | Keeps the compiler free to link BSL one day and needs no overlap rule. About 190 numbers in G!150 to G!699 appear in no registry row and no declaration, but only in runs of up to 19. |
| D5 | **Development host.** The **native Cambridge compiler** builds and verifies BSL, using the NCC.5 job pattern. The bootstrap toolchain is an optional offline cross-check only. | Accept. | The native compiler now runs routine builds without the bootstrap compiler, so one compiler builds, tests and ships BSL, matching the tape rule. This replaces the 14 December D5. |
| D6 | **Strings.** Historical length-prefixed byte strings only. Case and character-class routines are EBCDIC-aware and say so. No implicit translation of binary data. | Accept. | Keeps one ownership and capacity contract. A dynamic string type is a later, separate design. |
| D7 | **Test separation.** BSL gets its own permanent suite (next free number after 021, family name "bsl-...") in the YAML registry, reported separately. | Accept. | The separation work was done by RTR; only suites are added. Existing accepted suites are not re-run without cause. |
| D8 | **Naming.** Milestone "BCPL Standard Library", march prefix `BSL.n`, records in `packaging/milestones/bcpl-standard-library/`. Sources in a top-level `bcpl-standard-library/` directory (headers, one source per module, a YAML module manifest). | Accept. | Module manifest as YAML follows your standing rule for registry and configuration data. |
| D9 | **Duplication.** A BSL routine may wrap or alias a BLIB routine. BSL never renames or replaces BLIB. | Accept. | Preserves the historical library as evidence. |
| D10 | **Site independence.** Nothing a tape recipient would compile or run (headers, sources, example JCL, manuals) names `HERC02` or this bench's datasets. Build tooling uses logical dataset names resolved by `config/dspal.yaml`. The release milestone turns this into installable JCL. | Accept. | Suggested by the coordinator for the release that follows BSL. Cheap to hold from the first file; costly to retrofit. |

Not decided here and not proposed: the release or tape milestone, any install or promotion of BSL objects, and publicity material (kept out of the repository).

## Proposed BSL.0 work, once the owner approves D1 to D10 and opens BSL.0

1. **Offline (agent, one PR):** inventory record (BLIB exports, MR10 helpers, staged sources, fixture global use); contract draft with the final global range; module manifest schema (YAML) and a checker under `tools/checks/`; spike sources and expected results written independently of the implementation; header layout.
2. **Bench round A (owner runs one script, per the batching rule):** compile the spike module with `CAMB_LOAD(CBRCOMP)`, link with and without it, run: a call through the registered global, a selective-link case that omits the module, a duplicate-export rejection, and an unresolved-external case. Job-private datasets or `BOOT_DEVOBJ` candidates only. Evidence recorded from the owner's reported output only.
3. **Contract approval and BSL.0 closure proposal.** BSL.1 opens only on a separate yes.

## D4 rework (25 December 2026)

**Owner decision, 25 December 2026:** option B chosen on the decision card (strictly free numbers only, grouped by family). This settles the approach only. BSL.0 proposes the exact list; no number is allocated until the owner approves that list.

**Correction.** The first version of D4 called G!204 to G!288 an unassigned run. That was wrong: it read the registry rows only. A scan of every `GLOBAL` declaration on main (comments stripped, `GLOBAL $( NAME:n $)` blocks, numbers 0 to 699; one-pass text scan, not a full parse of computed references) finds **78 of those 85 numbers declared**, 58 of them in the native compiler's own sources (mostly `native-cambridge-compiler/headers/trnhdr`, for example CHECKDISTINCT:204, LOAD:231, DVEC:260, TRNLINE:288) and the rest in the preserved historical compiler and tool sources. The registry lists none of the compiler ones: it inventories `LIBHDR` and `CGHDR`, says it is not exhaustive, and says unlisted does not mean free. The whole of G!130 to G!199 is likewise declared by the historical compiler sources, and user programs conventionally start at G!150 (`FIRSTFREEGLOBAL`).

**What is free.** Against the registry rows plus every declaration found: about **190 numbers in G!150 to G!699**, but the longest run is **19** (G!371 to G!389), then 16 (G!434 to G!449), 12 (G!338 to G!349), and several of 8 to 10. No block of 64 exists.

**The real question.** An application and the compiler are separate load modules with separate global vectors. A number shared with a compiler-internal global collides only in an executable that links both. The registry's rule is to check the effective combined set of a real executable. So there are four ways to proceed:

| Option | What it is | What it costs |
| --- | --- | --- |
| **A. Share with compiler-internal numbers** | One block of up to 64 in the application-only free area (for example inside G!362 to G!599, where no application-linked declaration was found) | Rules out the compiler, or any tool that links compiler and BSL together, ever using BSL, until a renumbering (a breaking ABI change). Needs a registry rule recording the overlap and a checker that rejects a link containing both. |
| **B. Strictly free numbers only** (recommended) | Take the ~190 numbers no source declares, group each family inside one run (for example strings in 371 to 389, conversion in 434 to 449) | Numbers are scattered, not one tidy block. Needs BSL.0 to confirm them against computed references. Leaves the compiler free to use BSL. First cohort of about 70 routines fits, with little headroom. |
| **C. One dispatcher per family** | About 6 globals, routines selected by an opcode argument, in the style of BCEX/BCRG | Fits anywhere, but every call is slower and clumsier, and it departs from D3. Not preferred for ordinary BCPL routines. |
| **D. Hybrid** | Common routines on own numbers from the free runs, the rest behind a family dispatcher | Two calling styles to document. A fallback if B proves too tight. |

**Registry housekeeping, whichever option.** BSL.0 should also add to the registry the compiler declarations it omits (`TRNHDR` and the other native compiler headers and members, and the compiler-internal ranges from the historical sources), alongside the G!3 and G!112 entries below, so the next allocation is checked against recorded facts and not a rescan. The scan method becomes a checker under `tools/checks/`.

## Registry housekeeping proposed for BSL.0

The [NCC milestone closure](../native-cambridge-compiler/milestone-closure-20261225.md) leaves one registry obligation open: the Global Number Registry has no native-compiler entry for **G!3** and **G!112** (the NCC.1 record measured them distinct at start and equal after `F`; the [core runtime contract](../native-cambridge-compiler/ncc0-core-runtime-20261217.md) gives G!112 to COMPBLIB's `ABORT:112` and G!3 to the master). BSL.0 edits the same registry, so the proposal is to record both entries in the BSL.0 registry change, worded from those two records with no new allocation and no change of meaning. The owner approves the wording with the BSL.0 contract. Until the owner approves D1 to D10 and opens BSL.0, nothing in the registry changes.

## Authorization state

Authorized: BSL.0 offline work (inventory, contract draft, scan checker, spike sources and expected results, round A script draft). **Not authorized:** opening BSL.1 or later marches, any global allocation, bench or JES work, dataset changes, installation, promotion, tape or release work.

## Revision notes

- 2026-12-25 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): added registry housekeeping (G!3, G!112) proposal after the NCC closure.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): D4 reworked after the owner asked about the registry; candidate block G!204 to G!288 withdrawn (it is mostly declared by compiler sources).
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): recorded the owner's choice of option B for D4.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): recorded approval of D1 to D10 (D4 as option B) and the opening of BSL.0.
