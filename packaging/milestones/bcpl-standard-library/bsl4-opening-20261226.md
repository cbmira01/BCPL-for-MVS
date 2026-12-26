# BSL.4 — Integration and acceptance: opening record

**Status** — **OPENED by the owner, 26 December 2026** ("Proceed BSL4"). **Rules I1 to I10 below were CONFIRMED by the owner as recommended** (decision card, 26 December 2026, the answer "Confirm I1-I10 as recommended"). The offline implementation (plan step 1) is authorized and was done; **no bench run, clean rebuild, install, promotion, tape or release work is authorized** until the owner gives each its own Y.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; owner direction recorded above. Owner confirmation of I1 to I10: recorded above.

BSL.0 to BSL.3 are CLOSED (qualified). The library has 73 routines in six modules (sections `BSLSTR`, `BSLCVT`, `BSLMATH`, `BSLARR`, `BSLSORT`, `BSLCOLL`), registered ranges all full, and permanent suites 022, 023 and 024. Governing records: the [opening proposal](bsl-opening-proposal-20261225.md) (D1 to D10, approved; BSL.4 row: "cross-family and selective-link regression, library manual and examples, clean rebuild from Git, distribution-manifest proposal for the library payload"; exit gate "owner acceptance; qualifications recorded; release inclusion stays a separate decision"), the [BSL.3 closure](bsl3-closure-proposal-20261226.md) and the rules of BSL.1 to BSL.3, which carry over.

## Facts that shape the rules

- **Every earlier march tested one family at a time**, plus a few cross-family programs in BSL.3 (`BSLTX1`, `BSLTX2`) and a header-compatibility program (`BSLTH3`). Nothing yet links all six sections into one application, nor proves that every subset of sections selects and links correctly.
- **Nothing is installed.** BSL modules are built inside each job (R10). A recipient of a tape would need the sources, headers, a section table and JCL; none of that is packaged. D10 (no `HERC02` or bench names in anything a recipient runs) has been honoured in the sources but not yet checked across docs and example JCL.
- **A clean rebuild deletes everything in `workarea/`**, which currently holds the only copies of the BSL bench evidence (qualification 1 of each march). Per the owner's NCC.5 rule, what is worth keeping goes under `packaging/`, curated, before the gate.
- **The clean rebuild restores the native compiler and procedures only.** BSL needs no restoration; what the gate proves is that BSL builds and passes on a compiler rebuilt from Git.

## Scope

Four deliverables, no new routines and no new global numbers:

1. **Integration regression** — one permanent suite, **025 bsl-integration**.
2. **Library manual with examples** — `docs/Guide-to-the-BCPL-Standard-Library.md`, every example compiled and run by the suite.
3. **Clean rebuild from Git with the full regression** — the closing gate, run once.
4. **Distribution proposal** — a proposal record only: payload, placement, naming, section-table handling, and what the manifest schema needs. No manifest, tape or install change.

## Rules I1 to I10 (confirmed)

| ID | Rule | Recommendation |
| --- | --- | --- |
| I1 | **Scope and limits.** The four deliverables above and nothing else. No new routine, no new global, no use of the reserve (G!420 to G!429, G!492 to G!499), no change to any module's contract. A defect found by integration is fixed in the module and reported as a finding (with a regression case), not as a new feature. Cleanup items (printer-log scanning and the like) belong to the owner's later cleanup milestone. | Accept. |
| I2 | **Integration cases.** Suite 025 holds: (a) one application linking all six sections and calling a routine from each; (b) selective link of every one of the 63 non-empty subsets of the six sections, checked by the generated section table (and by unresolved-external behaviour where a subset omits a dependency, if any module depends on another); (c) larger cross-family workflows that combine three or more families (for example parse, sort, search and format; queue of strings; dynamic vector of converted numbers, dedupe and total); (d) duplicate-export and malformed-table rejection with all six present (RC 16 as in BSL.0); (e) a consistency check that `modules.yaml`, headers, sources and registry rows agree (offline). Subset linking may be sampled if the job step budget (255 steps) forces it; the sampling rule is stated in advance in the round script. | Accept. |
| I3 | **Both compile paths.** As in BSL.1 to BSL.3, every integration program is built on the direct and the text path, and the judge counts literal case ids. | Accept. |
| I4 | **Manual.** Markdown in `docs/`, linked from `docs/README.md` and the BSL README. Contents: purpose and status, how to use the library on MVS (headers, section table by hand and by the host generator, link and run example JCL with placeholders only), the result-code and ownership rules (R1 to R10, M1 to M10, S1 to S10 in plain words), one reference entry per routine (73) with signature, contract, result codes and a short example, the limitations list from the qualifications, and a troubleshooting section (compiler workspace limit, duplicate export RC 16, `GETVEC` failure). D10: no `HERC02`, no bench dataset names, no job cards. | Accept. |
| I5 | **Examples are tested.** Every example in the manual lives as a source file under `bcpl-standard-library/examples/`, is compiled and run in suite 025 with expected output written independently, and the manual includes it by path or copies it with a checked marker (an offline check fails if they differ). | Accept. |
| I6 | **Evidence first, then the clean rebuild.** Before the gate, the agent curates bench evidence for BSL.0 to BSL.4 into summaries under `packaging/evidence/` (job ids, return codes, counts, hashes of raw reports as reported by the owner; raw reports are not committed unless small and non-sensitive), and the gate script lists everything in `workarea/` that would be lost. The clean rebuild itself needs the owner's own separate Y, as for NCC.5. | Accept. |
| I7 | **Bench rounds.** **Round A:** one script, one Y: suite 025 build and run plus the example programs (job-private datasets, no install). **Round B:** one script, one Y: the closing gate, in this order: loss list, clean rebuild, suites 022 to 025, then 011 to 021 once, then production once with device cases, as the NCC.5 gate did. Agent-side checks first; evidence is recorded from the owner's reported output only. | Accept. |
| I8 | **No installs.** BSL objects stay job-private. The distribution proposal does not change `config/dspal.yaml`, any manifest or any production dataset, and creates no tape layout. | Accept. |
| I9 | **Distribution proposal content.** A record under `packaging/milestones/bcpl-standard-library/` that answers: what the library payload is (sources, headers, manifest YAML, section-table generator or hand-written table, example JCL, manual), whether a recipient gets objects or compiles from source, where it lives in the install namespaces, how the manifest schema must change to carry the payload (it currently refuses `native_compiler` with `cambridge_source` together), the COMPBLIB-versus-BLIB question left open by the NCC closure, and the rights position (preserve-first, no new grant; BSL is new project work). It recommends and does not decide; release inclusion stays a separate owner decision. | Accept. |
| I10 | **Acceptance.** BSL.4 ends with a closure proposal listing every qualification carried from BSL.0 to BSL.3 (the eleven of BSL.3 and the earlier ones), which ones BSL.4 resolves, and which remain. If the owner accepts it, that also closes the BSL milestone (qualified). The release milestone is not opened by that acceptance. | Accept. |

## Qualifications from BSL.3 and how BSL.4 treats them

| BSL.3 qualification | In BSL.4 |
| --- | --- |
| 1 Evidence on the bench only | Addressed by I6 for the evidence that exists. |
| 2 Hand-derived expected values | Carried (no independent BCPL implementation exists). |
| 3 Both ranges full | Carried; I1 forbids using the reserve. |
| 4 to 6 Unstable sort, minimal list API, unchecked handles | Carried and documented in the manual. |
| 7 Exhaustion depends on region | Carried; manual troubleshooting. |
| 8 ABEND-tolerant run not proven live | Carried. |
| 9 Compiler workspace limit | Carried; manual troubleshooting. |
| 10 Nothing installed | Addressed only as a proposal (I9); installation stays release work. |
| 11 Section table by hand; computed global references only grep-searched | Documented in the manual; carried. |

## Plan

1. **Offline, agent (one PR after the owner confirms I1 to I10):** registry-neutral changes only; examples, suite 025 sources and registry entry, subset-table generator calls, consistency checker, evidence summaries, manual, distribution proposal draft, round A and round B scripts, unit tests.
2. **Round A** (one Y), then fixes if needed.
3. **Round B, the closing gate** (one Y, after the evidence curation merges).
4. **Closure proposal.** The owner decides.

## Authorization state

Authorized: this record and, since the owner confirmed I1 to I10, the offline implementation of the plan's step 1. **Never authorized by this record:** bench runs (each round needs the owner's Y), the clean rebuild, installs, promotion, tape or release work, publicity.

## Revision notes

- 2026-12-26 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-26 — Claude Code (Claude Sonnet 5.5): recorded the owner's confirmation of I1 to I10 (as recommended) and the authorization state. Implementation note on I2(d): the malformed-table rejection proved in NCC.1 is not repeated in round A; BSL4E repeats only the duplicate export, with all six sections present. Subset linking covers all 63 subsets (no sampling), split over BSL4C and BSL4D.
