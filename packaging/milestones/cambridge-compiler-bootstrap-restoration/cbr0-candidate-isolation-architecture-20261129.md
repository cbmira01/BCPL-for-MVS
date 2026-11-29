# CBR.0 — Candidate build, installation and promotion isolation

**Project:** BCPL for MVS 3.8 Reconstruction  
**Date:** 29 November 2026 EST  
**Review baseline:** `9e1a20f8649b30337ed721ce7bcdfbc7d64ff054`  
**Status:** Owner-approved architectural decision; implementation and target verification pending.

## 1. Authority and decision

The owner accepted the candidate isolation recommendations and directed commitment and continuation of CBR.0 on 29 November 2026. This record refines the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md) and [ICINT20 bootstrap architecture](cbr0-icint20-bootstrap-architecture-20261128.md). Apply the existing [Git/MVS authority policy](../../operations/git-mvs-authority.md), [runtime development workflow](../../operations/runtime-development-workflow.md), [runtime object promotion policy](../../operations/runtime-object-promotion.md), and [nomenclature](../../architecture/runtime-and-library-nomenclature.md) at their applicable scope. Use current [dataset manifest](../../../config/dspal.yaml) identifiers rather than obsolete dataset names in historical records.

Distinguish authoritative Git source, private build artifacts, persistent installed candidates and accepted installed artifacts. Successful assembly, execution, march acceptance and production promotion are separate events. None automatically authorizes another.

## 2. Dataset ownership and isolation

| Logical dataset | CBR treatment |
| --- | --- |
| MR10_OBJ / MR10_LOAD | Preserve the accepted MR10 Kit Compiler and ICINT19. |
| BOOT_INTCODE | Preserve existing bootstrap INTCODE images including the existing CAMBCOMP. |
| BOOT_OBJ | Preserve accepted installed native Core Runtime and Base Library objects and other accepted members until separately approved promotion. |
| BOOT_DEVOBJ | Candidate native runtime, ordinary BLIB and compiler-specific COMPBLIB; select the intended variant at link-edit time. |
| CAMB_OBJ | ICINT20 relocatable object and native Cambridge Compiler object construction. |
| CAMB_LOAD | ICINT20 load module and eventual statically linked native Cambridge Compiler load module. |
| CAMB_INTCODE (approved proposed addition) | ICINT20-compatible ICLIB, BLIBI and restored interpreter-hosted Cambridge Compiler images, separate from BOOT_INTCODE. |
| EXT_OBJ | Preserve accepted installed optional System Extensions. |

Add only the proposed logical dataset CAMB_INTCODE, with DSN suffix BCPL.CAMBRIDG.INTCODE, at the owning implementation gate. The site high-level qualifier remains configuration-controlled. Exact allocation attributes, member naming, persistent staging mechanics and build-tool modifications remain detailed design obligations. This document does not edit the manifest or allocate any dataset.

Use job-private temporary datasets and source-selected assembly/link/run for initial bring-up. Use the existing Cambridge namespace for persistent ICINT20 and Cambridge-specific artifacts; their placement does not itself confer production acceptance. Keep candidate revisions distinguishable from accepted artifacts; do not overwrite accepted members without explicit promotion approval. Stage native runtime candidates in BOOT_DEVOBJ, with explicit dependency selection and no implicit fallback to BOOT_OBJ.

## 3. Noncircular bootstrap and execution selection

1. The preserved ICINT19/MR10 Kit Compiler path produces initial compatible library and compiler textual INTCODE decks, subject to the CBR.1/2 representation and source-dialect verification gates.
2. Independently assemble and link ICINT20 using IFOX and IEWL. Bring it up first with hand-written INTCODE, then its own compatible ICLIB/BLIBI, then the restored interpreter-hosted Cambridge Compiler.
3. Use the restored interpreter-hosted Cambridge Compiler to generate native objects from its own source components. Link the native compiler statically through IEWL in CBR.8.
4. Native compiler execution and native self-compilation remain outside this milestone. Preserve both interpreted environments independently.

The existing compile-mvs tool can select a CAMBCOMP image but hardcodes ICINT19 and MR10_LOAD; changing the image alone cannot select the restored environment. The existing run-intcode source-selected private path provides a starting point. Explicitly select the interpreter, load library, compatible INTCODE images, native runtime object library and BLIB variant. Missing dependencies must fail closed; deliberate use of unchanged accepted dependencies must be explicit and evidenced, not a silent fallback.

## 4. Build, candidate installation and promotion rules

- Begin with private source-selected assembly, compilation and linkage; inspect IFOX/IEWL diagnostics and focused target results.
- Install persistent candidates only after focused verification and explicit authorization. Identify exact artifacts and destination members before writing. Inspect actual IEWL resolution and effective global ownership as applicable.
- Use binary-safe MVS utilities for relocatable object decks and load-module handling appropriate to the dataset type; never use text-oriented dspal put on binary objects.
- Record Git revision and working-tree provenance, generated artifact hashes where practical, effective dataset/member identities, JES job identities, assembler/link diagnostics and verification results.
- Promote interdependent components as a coherent verified set, only by separate owner approval. No automatic promotion, hidden fallback or claim of atomic multi-member replacement. Preserve incumbent artifacts until promotion is authorized; stop on partial failure and follow an approved recovery plan.
- Integrate canonical unattended reconstruction and the applicable expanded full regression in CBR.9. Preserve the MR10/ICINT19 baseline, existing regression evidence, case 083 expected SKIP and published RC4 artifacts.

The existing recovery policy permits rebuilding from a known-good Git revision; exact incumbent binary rollback is not guaranteed. Record provenance and the applicable recovery qualification before any production write.

## 5. Evidence and remaining gates

This is an approved architectural plan, not MVS installation or verification evidence. Resident dataset contents, exact candidate allocation parameters, generated JCL and actual linkage remain to be verified. CBR.1 establishes the independent ICINT20 path, CBR.2 stages compatible interpreted libraries/compiler, CBR.4 establishes candidate native runtime and library selection, CBR.5–8 consume explicit compatible artifacts, and CBR.9 integrates reconstruction and regression. Detailed design and operational authorization remain with the owning march.

Direct Git was re-tested on 29 November 2026 using git ls-remote against refs/heads/main; DNS resolution of github.com failed (RC128). Authenticated GitHub operations remain functional. The separately named project charter remains unlocated.

Next CBR.0 obligation: independent MVS verification strategy and final reconciliation. No implementation, allocation, MVS submission, installation, promotion or march transition is authorized. CBR.0 remains OPEN; CBR.1–CBR.9 remain NOT STARTED.
