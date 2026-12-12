# CBR.9 — Design note: rebuilding ICINT20G and the restored compiler image from source

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.9](cbr9-opening-20261212.md)

**Status** — PROPOSED. The owner chose "new build tool and rebuild stage" (12 December 2026, decision card). The decisions D9 to D13 below await owner approval before any code. No MVS job is authorized by this note.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 12 December 2026; owner direction recorded above

Evidence here is the agent's reading of the repository on `main` after PR 72 (merge of the round A evidence); nothing was run. Two points are marked **unverified** where the repository did not show the answer.

## 1. Why this is needed

The [round A evidence](cbr9-round-a-evidence-20261212.md) ran the bootstrap suite on `CAMB_LOAD(ICINT20G)` with `CAMB_INTCODE(CBR6COMP)`. The canonical clean rebuild (`tools/reconstruction/contract.py`) does not produce either: it builds `ICINT19`, the shim-based `CAMBCOMP`, the runtime and the extensions. Its first destructive step purges every managed dataset, including `CAMB_LOAD` and `CAMB_INTCODE`, so a rebuild today would delete both members and not recreate them.

## 2. How the pieces are built today

- **`ICINT20G`** is reproducible from tracked files: `install-icint20g` generates the interpreter from `cambridge-compiler/asm/icintv20.asm` (the CBR.3 patch from `run-cbr3-fb80`, then `PROGVEC` 60001; X46 and the D8 trim are in the tracked source) and links it with IEWL. Only the install wrapper is missing from the rebuild.
- **The compiler image** is a section replacement on a *baseline*. The baseline INTIN is: the ten compiler units from `BOOT_INTCODE` (the CAMBBLD output, without `BOOTHOST`), a private `BLIBI`, the tracked candidate `ICLIB` (`cambridge-compiler/source/iclib.int`), and four wrapper records binding G!21, 23, 24 and 25 to X38, X39, X44 and X45. It is read from `workarea/cbr2-panel-06vd6oc8/CBCOMP.jcl`, an untracked bench artifact. A profile (`tools/checks/cbr5-compiler.py`, `PROFILES`) then recompiles selected sections from tracked sources with MR10 and replaces them in the baseline. The profile the owner approved as the interpreted-compiler default is `cbr8float`: the CBR.7 CG370 fixes, CGA keeping `PACKSTRING`, and the FLTOP READFLOAT helper in LEX.
- **Not yet traced (unverified).** The private `BLIBI` was "generated from the adapted MR10 library source" in CBR.2 job 2130 (`workarea/cbr2-blibi-b6DYKJ/blibi.intcode`). I did not find a tracked generator for it, and the stage 2 reading did not settle how the CBR.2 baseline compiler deck was assembled. The first step of the work is to trace this chain and either find the tool or add one.

## 3. Proposed approach

One tracked tool, `tools/bootstrap/build-restored-compiler`, run after the existing `CAMBBLD` stage:

1. **Inputs, all from the clean tree or the just-built `BOOT_INTCODE`:** the ten units, regenerated `BLIBI`, the tracked candidate `ICLIB` and wrappers, the profile sources.
2. **Interpreter:** build `CAMB_LOAD(ICINT20G)` by reusing the existing installer logic (not a second copy).
3. **Image:** assemble the baseline INTIN in a job-private step, replace the profile sections, audit the image with the existing section audit, and write `CAMB_INTCODE(RSTCOMP)`.
4. **Smoke test:** compile one fixture and a float-literal fixture through the new image under the new interpreter, with step return codes recorded.
5. **Additive and refusing:** it writes only `CAMB_LOAD(ICINT20G)` and `CAMB_INTCODE(RSTCOMP)`, refuses if a member exists unless an explicit `--replace` is given for exactly those two, and prints a rollback command. A `--prepare-only` mode writes the JCL without submitting. Jobs that write `CAMB_*` go through `dspal submit`.

## 4. Proposed decisions

| ID | Question | Recommendation |
| --- | --- | --- |
| D9 | Where the restored image comes from | Profile `cbr8float` over a baseline built from tracked sources and the rebuilt `BOOT_INTCODE` units, written as `CAMB_INTCODE(RSTCOMP)`. The installed `CBR6COMP` is not the final image; it stays as the round A evidence image until the rebuild passes. |
| D10 | Which members the rebuild recreates | `ICINT20G` and `RSTCOMP` only. `ICINT20F` and `CBR6COMP` are historical one-off installs: not recreated, recorded as lost to a clean rebuild, with their evidence records kept. |
| D11 | Rebuild stage placement | A new stage 6B in `tools/reconstruction/contract.py`, after `CAMBBLD` and its smoke test, with its own verification operations. Existing stages and the shim-based `CAMBCOMP` are unchanged until the owner approves the swap (D1 step 2). |
| D12 | Test and default selection after the rebuild | `CAMBRIDGE_ICINT20_IMAGE` and the `icint20g` suite default to `RSTCOMP` once round B passes; until then `CBR6COMP` stays the default. |
| D13 | Round order | B1 offline: trace the `BLIBI` source and write the tool and its tests (one PR). B2 bench: run the tool alone, additively, and compare the rebuilt image with `CBR6COMP` by running the `icint20g` suite and the A1 sample against it. B3: wire stage 6B into the reconstruction contract and docs (one PR). B4 bench: the full unattended destructive rebuild, only with your typed acknowledgment of the `tools/reconstruction/authorize` plan. Round C regression follows B4. |

## 5. Risks

- The `BLIBI` source chain (section 2) may need a new generator, which would itself need review against the historical library source.
- A rebuilt image will differ from `CBR6COMP` (CBR.7 and CBR.8 profile changes); B2 must classify those differences, not expect equality.
- B4 is destructive and takes the bench's MVS state to zero. It must come after B2 and B3 pass and after a baseline regression is saved.
- The `icint20g` suite references `CBR6COMP` today; the switch in D12 changes a permanent regression's input and must be recorded.

## Revision notes

- 2026-12-12 — Claude Code (Claude Sonnet 5.5): section 2 "Not yet traced" is resolved by bench comparison (owner-reported): the CBR.2 BLIBI is the MR10 kit `blib` with a four-byte `PACKSTRING` (as in `cambridge-compiler/tests/icint20/packstring.bcpl`); the `BYTESPERWORD` manifest is never read. The tool reproduces it as variant B and checks it against the installed BLIBI.
