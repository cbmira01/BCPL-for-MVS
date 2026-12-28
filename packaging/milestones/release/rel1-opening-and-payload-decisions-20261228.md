# REL.1 — opening and payload decisions (proposal)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; owner direction recorded below

**Status** — REL.0 CLOSED (qualified) and REL.1 OPEN as offline decisions, per the owner's "proceed rel1" (28 December 2026 01:56Z). **D1 to D7 APPROVED by the owner on 28 December 2026 13:02Z** ("D1, make the version read as 0.2.0-rc1; D2 thru D7, let's go as you recommend"), with D1 changed as shown below. The deliverables of D7 are drafted offline in the [schema review](rel1-schema-review-20261228.md); REL.1 CLOSED (qualified) on 28 December 2026; see the [REL.2 record](rel2-opening-and-decisions-20261228.md). Nothing here builds, installs, allocates a VOLSER in the registry, or runs on MVS. Source read at `main` 873e0be (after PR 191).

## Owner direction and REL.0 closure

The owner answered "proceed rel1" in the project chat to the card "Close REL.0 as CLOSED (qualified), and open REL.1 (payload decisions, offline)?". REL.0 is recorded CLOSED (qualified) with the four qualifications of its [result record](rel0-result-and-closure-proposal-20261228.md). REL.1 is offline only: decisions, manifest schema review and a draft manifest. No bench job, no tape, no registry change.

## Facts that bound the decisions (checked at `main`)

- Release RC4 (BC0004, published prerelease) is frozen: 21 logical datasets, profiles `mr10-only`, `native-only`, `combined`, `native_compiler: absent`, `cambridge_source: included` (historical source). Frozen manifests and registry rows stay untouched. BC0005 is a used private-test VOLSER.
- The validator refuses `native_compiler: included` together with `cambridge_source: included` ("pending a separate native-executable schema review"; NCC closure obligation 2), and `native_compiler: included` needs the nine compiler datasets and TA.6-style evidence.
- Owner rules already in force: tapes carry only the MR10 kit compiler and the native Cambridge compiler with its library, never the bootstrap compiler; nothing a recipient runs names `HERC02` (BSL D10); rights are preserve-first with no new grant.
- The native application link list (`native-cambridge-compiler/jcl/nccapp.jcl`) uses `NCCTEMPT`, `NCCLIB`, `NCCAPT`, `NCCIO`, `NCCMAIN`, `NCCSEC`, `NCCLEV` plus the `BCPLMEM`, `BCPLBYTE`, `BCPLRGS` boot objects. `CAMB_LOAD` holds `ICINT20G` (bootstrap, not for tape) and `CBRCOMP` (native, from the digest-checked seed image in Git). The BSL needs the same runtime list.

## Decisions proposed (each with a recommendation)

| ID | Decision | Recommendation | Why |
| --- | --- | --- | --- |
| D1 | Release identity | **As approved: `BCPL-0.2.0-rc1`** (not `0.1.0-rc5` as first proposed) with the next unused VOLSER `BC0006` (BC0001 to BC0005 used). The registry row is written only when the candidate is frozen (REL.3), not now. | The release adds a native compiler and a library, so it is not another try at RC4's contents. |
| D2 | Payload | One `combined` profile that carries: MR10 kit (as RC4), the native Cambridge compiler (`CBRCOMP` load module, `NCC*` runtime objects, `NCCLIB`, sources, assembly, `NCCRT`/`NCCAPP`/`NCCREB`/`NCCMOD`/`NCCDBG` procedures), Core Runtime objects, historical Base Library, coroutines, the three System Extensions, and the BSL. Bootstrap compiler, `ICINT20G` and all host tools stay off tape. | Matches the tape rule and the NCC and BSL closures. |
| D3 | Historical Cambridge source beside the native compiler | Carry both (`native_compiler: included` and `cambridge_source: included`), which needs the validator and schema review as a REL.1 deliverable. | The native compiler is built from that source and self-compilation on the recipient needs it; preserve-first favors keeping the evidence on the tape. |
| D4 | BSL on tape | Option B of the [BSL distribution proposal](../bcpl-standard-library/bsl4-distribution-proposal-20261226.md): headers, sources, six object decks, samples and manual as four datasets, in the native-carrying profiles only. | Ready to link on day one, sources kept for audit; objects rebuilt and compared at freeze time. |
| D5 | Libraries (BLIB vs COMPBLIB, native vs historical) | Ship what the shipped link jobs use: `NCCLIB` and the BOOT runtime objects including `BLIB`, as the ten-member `BOOT_OBJ` contract. No separate COMPBLIB object exists in the managed datasets, so there is nothing further to choose; the sample JCL names `NCCLIB`. I have not verified this against a tape-installed system. | Follows the actual link lists; avoids shipping an unused variant. |
| D6 | Native compiler proof on the recipient | The release is not claimed to carry a working native compiler until REL.3 shows, from tape alone on a clean HLQ, install, compile of an example, link, run, and self-compilation with the shipped `CBRCOMP`. | Native application generation is not native compiler execution (AGENTS.md section 1). |
| D7 | REL.1 deliverables | Offline only: (a) the approved payload decision record; (b) the manifest schema review that lets `native_compiler` and `cambridge_source` coexist, with validator change and unit tests; (c) a draft, unfrozen manifest for rc5 with the new `native` and `bsl` groups; (d) a site-independence checklist and checker extension for generated members (no `HERC02`, no job card). REL.1 closes on the owner's approval of these. | Keeps the bench out until a design exists to test. |

## Version numbering rule (owner-approved 28 December 2026 13:10Z)

The owner approved the rule ("Record the numbering rule you proposed"). It is recorded in [release-version-and-volser-registry-decisions-20261108.md](../../distribution/release-version-and-volser-registry-decisions-20261108.md), which had left version semantics open.

- The rc number rises when the same planned contents are fixed or rebuilt.
- The third number (0.2.1) is for fixes to a finished release, with nothing new added.
- The middle number (0.3.0) is for new capability such as a compiler, library or extension.
- 1.0.0 is for when the owner calls the project stable; suggested prerequisites: an install from tape on an untouched TK5 (REL.4) and the rights question settled (REL.5).
- The VOLSER counts tapes and is independent of the version. `0.1.0` stays at rc4; a final `0.2.0` would need its own tape, VOLSER and install check.

Follow-ups outside this record, not done: `tools/distribution/create-release` proposes the next rc of the highest version (today `0.1.0-rc5`) when given no version, and both `How-to-Create-a-Release-Candidate.md` files use rc5 as the example. REL.3 passes the version explicitly; the tool and the guides still need correcting before REL.3 relies on them.

Not decided here: rights and publication (REL.5), the untouched-TK5 proof (REL.4), where the manual lives on tape (documentation decision after D4), builds from MVS alone.

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): REL.0 closure and REL.1 opening recorded; D1 to D7 proposed.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the owner's approval of D1 (0.2.0-rc1) and D2 to D7; version rule recorded as proposed.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): the owner approved the numbering rule; recorded in the registry decisions record.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): status line points to the REL.1 closure.
