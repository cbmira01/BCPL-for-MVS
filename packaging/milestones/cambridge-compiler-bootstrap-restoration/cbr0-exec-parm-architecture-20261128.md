# CBR.0 — EXEC PARM architecture

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 28 November 2026 EST  
**Review baseline:** `145749892da1cb0564355496d60a9032bbd32646`  
**Status:** Owner-approved architecture and documentation commitment; implementation remains gated.

## 1. Scope and authority

This record refines decisions 4, 5 and 14 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md) and the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md). It preserves the [ICINT20 bootstrap architecture](cbr0-icint20-bootstrap-architecture-20261128.md) and independent MR10 bootstrap. The owner approved the recommended parameter architecture and directed commitment and continuation of CBR.0.

## 2. Historical contract

The surviving [DOCMEMO](../../../richards-bcpltape/km10/docmemo), Appendix A.2 (FINDPARM, lines 395–399; PARMS, lines 704–707) and Appendix A.8 (lines 1165–1207), distinguishes the runtime directive prefix from the application parameter string. An initial dollar sign introduces a directive field terminated by a matching dollar sign. The runtime consumes that field; the remaining characters, beginning immediately after its closing delimiter, form the packed BCPL string published as PARMS:45 and passed to START. FINDPARM:39 creates an input stream from the parameter string, returning its characters, a newline and ENDSTREAMCH. An empty directive field is valid; a malformed runtime option string historically terminates with completion code 88.

| Historical directive | Documented meaning |
| --- | --- |
| nK | Reserve n kilobytes for buffers and other non-stack runtime storage |
| nG | Global-vector allocation increment, rounded to an even number |
| nI | Initialize the first n kilobytes of stack with marker patterns |
| nT | Timeout interception cleanup allowance in centiseconds; zero disables interception |
| D | Disable STAE and SPIE exits |

These are not compiler switches. In particular nK is not a direct request for n kilobytes of stack, and nI specifies initialization extent, not stack allocation.

The preserved [BCPLCLG](../../../richards-bcpltape/sys1/userproc/bcplclg) procedure uses `PARM='$0T&IOSPACE.$&LISTC.&PARMC'`. The [compiler master](../../../richards-bcpltape/bcplib/bcpl/bcpl), lines 138–214, selects FINDPARM(), interprets first-phase options up to slash/newline/EOF, then interprets code-generator options and closes the stream. The first-phase Pnnn reserves free procedure stack within the available stack/workspace; generator P enables counting instrumentation. The historical load-and-go G option is outside the milestone.

## 3. Current reconstructed behavior

- Native [BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) captures the MVS R1 parameter-list pointer and passes it to IOINIT. It binds FINDPARM but does not initialize G!45 PARMS or process the historical directive prefix.
- Native [BCPLIO](../../../bootstrap-toolchain/asm/bcplio.asm), IOPARMST and RDPM, reads the raw length-prefixed MVS EXEC PARM bytes, then produces a newline and EOF with separate replay state. [Regression 108](../../../tests/bootstrap/108-findparm-stream/README.md) covers selection independently of BCPIN, not the historical prefix or START argument contract.
- The [bootstrap host shim](../../../bootstrap-toolchain/bootstrap-cambridge/bootstrap-host.bcpl) implements FINDPARM through CAMBPARM and wraps stream operations. MR10 OPTIONS DD remains separate; [ICLIB](../../../mr10-kit-compiler/source/iclib.int) has no FINDPARM implementation.
- The original historical BCPLMAIN assembler source is missing, as recorded in the [tape index](../../../richards-bcpltape/INDEX). DOCMEMO establishes the intended interface, not the exact original machine-code implementation.

## 4. Approved architecture

Restore the separation between runtime initialization and application parameters in both Cambridge execution environments.

1. Preserve historical dollar-delimited runtime option syntax, with runtime-owned parsing before application option interpretation.
2. Publish the unconsumed parameter string through historical PARMS:45, with packing appropriate to the execution environment (ICINT20 internal ASCII; native EBCDIC). FINDPARM:39 supplies this string as a selectable stream, followed by one newline and EOF.
3. Reconcile the historical START argument contract during implementation design and verification; do not infer that the current native startup or interpreted entry already supplies it.
4. Leave compiler option interpretation entirely to the Cambridge Compiler. Preserve the distinction between first-phase Pnnn, generator P and native runtime storage allocation.
5. Preserve the accepted MR10 OPTIONS DD and independent MR10/ICINT19 path. ICINT20 PROGVEC remains fixed at assembly time, obtained dynamically; no runtime option shall resize it. Retain CAMBPARM until its replacement is verified.

Comprehensive implementation of historical runtime directives is not required for this milestone. Explicitly identify unsupported directives rather than silently ignoring them. The owner subsequently approved the project-specific nS native runtime directive; see the [native stack architecture](cbr0-native-stack-architecture-20261128.md). The supported subset of historical directives, diagnostic behavior for recognized but unsupported directives, and exact supported native stack capacities remain unresolved. No other new runtime directive is allocated.

## 5. Verification obligations

In CBR.2 and CBR.4, as applicable, verify real EXEC PARM delivery on MVS, empty and plain parameters, empty and supported runtime prefixes, malformed and unsupported directives, preservation of the unconsumed string including spaces and delimiters, correct character encoding, PARMS and START consistency, FINDPARM newline/EOF and replay, selection and closure independent of dataset streams, and first-phase versus generator option processing. Establish the intended failure/return-code contract before implementation and verify it independently using JES and expected output. Preserve existing parameter-stream regression and MR10 bootstrap behavior; compiler-dependent verification may continue in CBR.8.

No implementation, MVS operation, new allocation, promotion or march transition is authorized by this record.
