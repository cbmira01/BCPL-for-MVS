# BSL — Opening proposal and decisions D1 to D10

**Status** — **PROPOSED, for owner decision.** The owner said "proceed BSL" on 25 December 2026. That directs this preparation; it does not answer D1 to D10, open a march, allocate a global number, install anything or authorize bench work. Opening BSL.0 and each later march needs the owner's own approval (`AGENTS.md` section 3).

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
| D4 | **Global numbers.** Allocate one contiguous block, at most 64 slots for the first cohort. Candidate: **G!204 to G!288**, the unassigned run between the System Extensions (200 to 203) and native coroutines (289 to 300), taking no more than needed. BSL.0 scans all fixtures, tests and the 150-and-up user-program habit before proposing the final range. The inherited G101 to G116 numbers of the staged helpers are not carried over. | Accept the candidate block for BSL.0 to verify. **No allocation until you approve the exact range** in the BSL.0 contract. | Keeps BSL out of the zone user programs commonly claim (150 and up) and out of the compiler's slots. "Unlisted is not free", so it is measured first. |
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

## Registry housekeeping proposed for BSL.0

The [NCC milestone closure](../native-cambridge-compiler/milestone-closure-20261225.md) leaves one registry obligation open: the Global Number Registry has no native-compiler entry for **G!3** and **G!112** (the NCC.1 record measured them distinct at start and equal after `F`; the [core runtime contract](../native-cambridge-compiler/ncc0-core-runtime-20261217.md) gives G!112 to COMPBLIB's `ABORT:112` and G!3 to the master). BSL.0 edits the same registry, so the proposal is to record both entries in the BSL.0 registry change, worded from those two records with no new allocation and no change of meaning. The owner approves the wording with the BSL.0 contract. Until the owner approves D1 to D10 and opens BSL.0, nothing in the registry changes.

## Authorization state

Authorized: this record and its pull request. **Not authorized:** opening any march, any global allocation, bench or JES work, dataset changes, installation, promotion, tape or release work.

## Revision notes

- 2026-12-25 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): added registry housekeeping (G!3, G!112) proposal after the NCC closure.
