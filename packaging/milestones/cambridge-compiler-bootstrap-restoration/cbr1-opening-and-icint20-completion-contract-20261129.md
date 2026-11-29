# CBR.1 — Opening and ICINT20 completion and failure contract

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.1 — ICINT20 and Word Representation  
**Date:** 29 November 2026 EST  
**Review baseline:** `05fa5c850366ad98c6d65a6bbd45f43ac0267da1`  
**Status:** OPEN — owner authorized opening, establishment of the completion and failure contract, commitment and continued design. Implementation and MVS verification pending.

## 1. Authority and opening

CBR.0 is CLOSED (qualified). The owner explicitly opened CBR.1 by handoff and subsequently directed: “Approved: stablish the **ICINT20 completion and failure contract**. Commit, proceed”. CBR.2–CBR.9 remain NOT STARTED. Apply the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md), [ICINT20 architecture](cbr0-icint20-bootstrap-architecture-20261128.md), [candidate isolation](cbr0-candidate-isolation-architecture-20261129.md), [verification strategy](cbr0-independent-verification-strategy-20261129.md) and [X-class registry](../../architecture/intcode-x-class-instruction-registry.md). The detailed numeric RCs and diagnostic representation below are delegated implementation-design choices under that direction, not separately quoted owner decisions.

## 2. Source evidence and problem

[ICINT19](../../../mr10-kit-compiler/asm/icintv19.asm), blob da1b3241c01c2704e0ca017b84fe0d159ecd299c: X22 returns zero (lines 1091–1092), X30 returns A (1153–1154), INTERROR returns -1 (818–840), and OP1BAD returns -2 (865–867). All converge at INTRTN. Main reports EXECUTION CYCLES and CODE, calls MAPSTORE for negative values, closes streams, frees storage and returns RC0 (326–349). Loader diagnostics can continue loading rather than reject malformed input (407–413, 467–495, 659–689). The interpreted result alone cannot distinguish application STOP(-1) from detected interpreter failure. The [run-intcode](../../../tools/mr10/run-intcode) output extraction currently starts at INTCODE SYSTEM ENTERED and ends at the execution line or MAPSTORE terminator; a pre-execution loader failure needs explicit handling in the candidate evidence path. Preserve the MR10 tool behavior for ICINT19.

## 3. ICINT20 completion contract

| MVS step RC | Completion class | Meaning |
| ---: | --- | --- |
| 0 | SUCCESS | X22, or X30 with A=0, and no detected fatal host failure |
| 8 | PROGRAM | X30 with any nonzero signed 32-bit A |
| 12 | INTERPRETER | Detected malformed loading, unsupported instruction, critical storage bounds or other detected interpreter fault |
| 16 | HOST | Detected fatal host initialization, storage acquisition or service/cleanup failure that prevents completion |

These are normalized MVS RCs, not a truncation, absolute value or low-order-bit projection of A. X22 and X30 retain their registered semantics. Record termination origin separately from the interpreted result. A program stopping with -1 or -2 remains PROGRAM, not INTERPRETER. No interpreted result is invented when execution has not terminated normally. For detected interpreter failure retain a separate diagnostic identifier and relevant context; existing negative interpreter diagnostic values may be retained as diagnostic details, not as application results. A fatal host fault takes precedence over an earlier normal program termination; preserve that earlier result if one exists. No recoverable host-service return is automatically a fatal host error: e.g. FINDINPUT/FINDOUTPUT returning zero for unavailable DDs retains its service contract. Do not introduce new X-class numbers or global assignments.

MVS abends, including unrecovered macro or hardware failures, are not normalized to one of these RCs. No general abend interception is promised. Missing, inconsistent or incomplete evidence is not success.

## 4. Diagnostics and lifecycle

Provide one recognizable terminal summary on controlled paths where SYSPRINT is usable, with class, phase (INITIALIZATION, LOAD, EXECUTION or CLEANUP), normalized RC, result-present indication and exact signed result when present, and stable diagnostic identifier when applicable. Proposed textual grammar: `ICINT20 COMPLETION CLASS=... PHASE=... RC=... RESULT=... REASON=...` (use NONE for absent result or reason). Split into documented bounded records if necessary; no line truncation. Preserve execution-cycle reporting and the existing execution line where useful for normal interpreted termination; place summary where candidate output extraction captures it. Verify exact signed decimal formatting including -2147483648 independently. Loader failures need no execution banner or invented cycle/result record. Update the candidate evidence path to recognize them rather than changing the preserved MR10 behavior.

Diagnostics must distinguish loader capacity, label/global index, malformed operand/fixup, unsupported instruction, program/store bounds, call-frame and APTOVEC bounds, invalid host-name length where fatal, and host allocation failure, with relevant offending value or location where available. Exact reason identifiers are detailed implementation work. Preserve useful trace/MAPSTORE diagnostics with validated extents; do not invoke a frame walk on uninitialized state. Controlled loader failures must not enter INTERPRT. Controlled exits share cleanup, release only acquired resources and close only owned/open streams. Use conditional GETMAIN and check its actual result before use. Preserve the normalized RC across cleanup and register restoration; verify actual IFOX macro expansion and JES step RC. Emit summary after observable cleanup outcomes are known where practical, before closing its output stream; a later failure or abend overrides a preliminary summary. JES and interpreter evidence must agree for acceptance.

## 5. Verification obligations

Use private IFOX/IEWL/GO jobs and independently written INTCODE without BLIBI first. Test X22, X30 with 0, 1, -1, -2, 4096, 2147483647 and -2147483648; require exact interpreted result and mapped JES RC. Test unsupported X0 (unassigned), malformed load and out-of-range label/global references, loader exhaustion, OP1, OP6 and APTOVEC failures, recoverable missing DD and a controlled fatal host failure when a safe reproducible method is available. Require diagnostic class, phase and reason, absence of execution after loader failure, and correct cleanup without unexpected abend. A forced failure fixture is not proof of real GETMAIN exhaustion; distinguish evidence scopes. Preserve intentional ICINT13 unsupported-X38 negative test. Preserve ICINT19 RC0 behavior and MR10 smoke/regression evidence at the changed scope. Actual MVS evidence and permanent regression coverage remain acceptance gates.

## 6. Next design and qualifications

Proceed with detailed storage/loader design, source audit reconciliation and independent hand-written fixtures. Retain fixed assembly-time PROGVEC, dynamic allocation, four-byte MSB-first packing, internal ASCII, initial 700 globals and X1–X37. Candidate initial 40,001-word capacity is a proposed controlled-fixture starting point only; final capacity requires measured target headroom. Separate ICINT20 source/entry/load identity and direct byte instructions are design recommendations pending detailed implementation review. No runtime-configurable PROGVEC or selectable two-byte mode. CBR.2 owns full library and host-service restoration; CBR.3 owns X38/X39 allocation. Preserve accepted artifacts and require separate MVS operation, staging and promotion approval. The 2016 lexical representation matches still require relevant semantic reconciliation. The separately named charter remains unlocated. Direct Git retry on 29 November returned RC128 (github.com DNS resolution failure); authenticated GitHub access remains functional. No resolver change, implementation, MVS execution or promotion is claimed by this document.
