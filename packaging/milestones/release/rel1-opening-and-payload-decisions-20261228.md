# REL.1 — opening and payload decisions (proposal)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; owner direction recorded below

**Status** — REL.0 CLOSED (qualified) and REL.1 OPEN as offline decisions, per the owner's "proceed rel1" (28 December 2026 01:56Z), read as the first option of the closure card. Decisions D1 to D7 below are **proposed, not approved**. Nothing here builds, installs, allocates a VOLSER in the registry, or runs on MVS. Source read at `main` 873e0be (after PR 191).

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
| D1 | Release identity | Next candidate `BCPL-0.1.0-rc5` with the next unused VOLSER `BC0006` (BC0001 to BC0005 used). The registry row is written only when the candidate is frozen (REL.3), not now. | Same line as RC1 to RC4 and the owner's existing registry rules. A different version scheme (for example 0.2.0-rc1) is the owner's call; I see no technical need. |
| D2 | Payload | One `combined` profile that carries: MR10 kit (as RC4), the native Cambridge compiler (`CBRCOMP` load module, `NCC*` runtime objects, `NCCLIB`, sources, assembly, `NCCRT`/`NCCAPP`/`NCCREB`/`NCCMOD`/`NCCDBG` procedures), Core Runtime objects, historical Base Library, coroutines, the three System Extensions, and the BSL. Bootstrap compiler, `ICINT20G` and all host tools stay off tape. | Matches the tape rule and the NCC and BSL closures. |
| D3 | Historical Cambridge source beside the native compiler | Carry both (`native_compiler: included` and `cambridge_source: included`), which needs the validator and schema review as a REL.1 deliverable. | The native compiler is built from that source and self-compilation on the recipient needs it; preserve-first favors keeping the evidence on the tape. |
| D4 | BSL on tape | Option B of the [BSL distribution proposal](../bcpl-standard-library/bsl4-distribution-proposal-20261226.md): headers, sources, six object decks, samples and manual as four datasets, in the native-carrying profiles only. | Ready to link on day one, sources kept for audit; objects rebuilt and compared at freeze time. |
| D5 | Libraries (BLIB vs COMPBLIB, native vs historical) | Ship what the shipped link jobs use: `NCCLIB` and the BOOT runtime objects including `BLIB`, as the ten-member `BOOT_OBJ` contract. No separate COMPBLIB object exists in the managed datasets, so there is nothing further to choose; the sample JCL names `NCCLIB`. I have not verified this against a tape-installed system. | Follows the actual link lists; avoids shipping an unused variant. |
| D6 | Native compiler proof on the recipient | The release is not claimed to carry a working native compiler until REL.3 shows, from tape alone on a clean HLQ, install, compile of an example, link, run, and self-compilation with the shipped `CBRCOMP`. | Native application generation is not native compiler execution (AGENTS.md section 1). |
| D7 | REL.1 deliverables | Offline only: (a) the approved payload decision record; (b) the manifest schema review that lets `native_compiler` and `cambridge_source` coexist, with validator change and unit tests; (c) a draft, unfrozen manifest for rc5 with the new `native` and `bsl` groups; (d) a site-independence checklist and checker extension for generated members (no `HERC02`, no job card). REL.1 closes on the owner's approval of these. | Keeps the bench out until a design exists to test. |

Not decided here: rights and publication (REL.5), the untouched-TK5 proof (REL.4), where the manual lives on tape (documentation decision after D4), builds from MVS alone.

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): REL.0 closure and REL.1 opening recorded; D1 to D7 proposed.
