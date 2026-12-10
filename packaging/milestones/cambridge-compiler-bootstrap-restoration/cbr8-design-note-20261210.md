# CBR.8 — Design note: source restoration and native compiler construction

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.8](cbr8-opening-20261210.md)

**Status** — PROPOSED. Decisions D1 to D5 await owner approval. No MVS job is authorized by this note.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction recorded in the [opening record](cbr8-opening-20261210.md)

Evidence in this note is the agent's offline reading of the repository records named. No target evidence has been gathered in CBR.8, and the sources behind the ledger below were not re-read line by line for this note; stage 2 does that.

## 1. Starting point

- The restored interpreter-hosted compiler does not exist yet in the sense of the milestone: the compiler running under ICINT20 today was compiled by the MR10 Kit Compiler from demoted source (`make-demoted.py`, 13 transformation rows in the [inventory](cbr0-source-demotion-inventory-20261128.md)).
- `bootstrap-host.bcpl` still exists and is referenced by `prepare-bootstrap`, `config/dspal.yaml` and the source-selection manifest. Its five services have target-tested replacements from CBR.2 to CBR.4 (DATE, WRAPOUTPUT, FINDPARM, UNRDCH, SKIPREC), but the closure records do not show a build with the shim absent.
- CBR.5 and CBR.6 proved object generation (textual and direct) and floating point on application programs, not on the compiler's own components.

## 2. Proposed approach

**Two-generation build with a fixed point.** The MR10-built, demoted compiler is the *seed*. It runs under ICINT20 and compiles the **undemoted** historical source (SYN, TRN, CG, master, BLIB as preserved), producing the *restored compiler* in INTCODE. The restored compiler then compiles the same source again. If its output equals the first generation's output, the restored compiler reproduces itself at the INTCODE level, which is strong independent evidence that the demotions are no longer needed. This is an INTCODE-level fixed point only; it says nothing about native execution.

**Ledger of transformations.** Each of the 13 inventory rows gets a status: *removed* (restored source compiles and behaves), *retained for the MR10 seed path only* (documented, unreachable from the restored path), or *retained with justification* (for example the static treatment of `$LOAD$`, and the ASCII host to EBCDIC target conversion in row 12, which the inventory already says must not be blindly removed). `make-demoted.py` stays as the seed generator. The restored path adds a separate, much smaller preparation step rather than editing the seed generator, so MR10 baselines stay intact.

**Native construction.** The restored compiler compiles each component (the nine separated units plus master and library sections) to native S/370 objects. Component list and dependency graph come from the stage 2 audit. Compiler libraries (COMPBLIB and ABORT per decision 2) are built as approved in the CBR.0 architecture, dependencies resolved, and IEWL produces the load module. Everything lives in job-private or approved candidate namespaces; nothing is installed.

## 3. Owner decisions requested

| ID | Question | Recommendation |
| --- | --- | --- |
| D1 | Build strategy | Two-generation build from undemoted source with an INTCODE fixed-point comparison as the evidence for removing demotions |
| D2 | Where the seed generator stays | Keep `make-demoted.py` unchanged as the MR10 seed generator; add a separate restored-path preparation with documented residual transformations only |
| D3 | Retiring `bootstrap-host.bcpl` | Retire in two steps: first a build and focused test run with the shim absent (round A), then removal from the manifests only after that passes; the file itself stays in the tree until CBR.9 reconstruction passes |
| D4 | Complete static construction path | Textual (CBR.5 proven) is the primary complete path to the load module; the direct binary path is verified on every component at object level and linked as a second path if round C allows. Either way both paths are covered at the scope the milestone requires |
| D5 | Carried-in items | In scope: READFLOAT restoration, first-phase F and A, `$LOAD$` audit, compiler-dependent ABORT tests. MAPSTORE wide-count: leave as a recorded qualification unless the compiler build needs it. Remaining as listed in the opening record |

## 4. Risks and unknowns

- Whether the preserved Cambridge source compiles under the seed unchanged is unknown; row 7 (LEX word table) and row 12 (CODE370) have open questions in the inventory.
- A fixed point can mask a defect shared by both generations; independent expected results (error cases, F behavior, native object checks) remain required.
- Native compiler size, global vector use and external symbol resolution are not yet inventoried; the 4,095-word CG370 ceiling bracket from CBR.5 may bite on large compiler sections.
- Linking proves static construction only. Native execution is not authorized.

## Revision notes

- None yet.
