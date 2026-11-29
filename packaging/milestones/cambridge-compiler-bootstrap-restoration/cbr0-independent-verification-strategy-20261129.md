# CBR.0 — Independent verification strategy

**Project:** BCPL for MVS 3.8 Reconstruction  
**Date:** 29 November 2026 EST  
**Review baseline:** `e52f687aed1d3d76a192ae06d2435c9c09323dce`  
**Status:** Owner-approved verification architecture; implementation and target evidence pending.

The owner explicitly approved this strategy and directed commitment on 29 November 2026. Apply it under the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md), [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md), [candidate isolation architecture](cbr0-candidate-isolation-architecture-20261129.md), and existing [test suite contracts](../../../tests/README.md).

## 1. Verification principle

No newly restored component shall be its own sole verification oracle. Self-consistent compiler/runtime round trips supplement, but do not replace, independently established expected results and actual MVS evidence. Distinguish source inspection, offline checks, assembly, linkage, execution, candidate installation, and production regression. Reuse existing verification infrastructure rather than introduce another framework.

## 2. Independent authorities by owning march

| March | Component and independent verification |
| --- | --- |
| CBR.1 | ICINT20: hand-written textual INTCODE and independently calculated results; expected hexadecimal word/byte values and System/370 storage inspection; preserve ICINT19 and MR10 independently. |
| CBR.2 | BLIBI, ICLIB and host services: focused real BCPL programs with predetermined results; actual JCL allocations, MVS utilities and assembler probes; verify the compatible compiler's emitted CODE through IFOX, IEWL and native application execution. |
| CBR.3 | Historical record I/O: independently generated MVS datasets, exact binary comparisons, record boundaries, EOF, exceptional paths and stream state; formal X-class allocation gate. |
| CBR.4 | Native Core Runtime and compiler library variants: assembler probes, effective global-vector ownership, independently expected parameter/stack/service results, actual IEWL selection and native BCPL execution. |
| CBR.5 | CG370: IFOX listings, independent ESD/TXT/RLD/END inspection, IEWL maps and cross-reference, native application execution through both supported object pathways. |
| CBR.6 | Floating point: independent actual System/370 floating-point instructions, expected hexadecimal representations and native program results, not candidate compiler/helper round trips alone. |
| CBR.7 | Checking and counting: predetermined execution counts, independently inspected raw counter words, MAPSTORE results, controlled stack overflow and frame metadata. |
| CBR.8 | Native Cambridge Compiler: object inventory, effective global and external-symbol resolution, intended entry and successful static IEWL linkage. No execution or self-compilation of the native compiler. |
| CBR.9 | Canonical unattended reconstruction, independent installed inventories and applicable expanded full regression, with accepted preservation and scope qualifications. |

The individual approved CBR.0 architecture records govern their detailed verification obligations; this table neither replaces nor weakens those obligations.

## 3. Required evidence

For each significant verification, retain:

- Git revision and exact component, source, library and candidate selection.
- Generated JCL and actual JES payload job identity.
- Expected results established independently of the candidate.
- Actual results and applicable diagnostics, return codes, IFOX severity, IEWL maps and interpreted completion records.
- Explicit acceptance scope and remaining limitations.

ICINT19 can return MVS RC0 despite interpreted-program failure; inspect interpreted completion records as well as JES return codes. Establish the ICINT20 completion contract in CBR.1 rather than assuming it. Preserve raw evidence privately as applicable, including failures, and record reproducible acceptance references without credentials. An installed inventory does not prove binary identity or execution; assembly/linkage do not establish application behavior.

## 4. Regression policy

Preserve the accepted DR.5 consolidated production baseline of **219 PASS / 0 FAIL / 1 expected SKIP / 0 BLOCKED** at its recorded revision. See the [DR.5 final evidence reconciliation](../documentation-refactoring/dr5-final-evidence-reconciliation-and-closure-recommendation-20261127.md) for exact scope, per-suite results, and qualifications. The expected SKIP is [native case 083 — Instrumented outstanding storage reclamation](../../../tests/bootstrap/083-instrumented-storage-reclamation/README.md), which requires source-only instrumentation. It is not the distinct historical MR10 fixed-stack failure. Preserve both dispositions.

Develop permanent regression cases in their owning marches. Perform focused verification as components change, with canonical reconstruction and the expanded full regression in CBR.9. Do not repeat previously accepted campaigns without scope change or demonstrated defect, weaken existing oracles, silently substitute profiles, or reclassify failures as skips. Preserve installed and source-selected distinctions and explicit JES device authorization gates.

## 5. Remaining gates

No implementation, allocation, MVS submission, installation, promotion or march transition is authorized by this record. The separately named project charter remains unlocated. Direct Git access continues to fail DNS resolution (RC128); authenticated GitHub operations remain functional. Next: final architectural reconciliation and owner acceptance of CBR.0. CBR.0 remains OPEN; CBR.1–CBR.9 remain NOT STARTED.
