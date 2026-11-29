# CBR.0 — Historical runtime services reconciliation

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 28 November 2026 EST  
**Review baseline:** `8cf1becfbafbbaf5165952ea3e994b47262cf421`  
**Status:** Architecture accepted by owner direction to commit and proceed; implementation remains gated in CBR.2/CBR.4.

## 1. Scope

Refines decision 14 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md) and [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md). FINDPARM is separately governed by the [EXEC PARM architecture](cbr0-exec-parm-architecture-20261128.md). Preserve the [Global Number Registry](../../architecture/global-number-registry.md), [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md), MR10/ICINT19 and accepted baselines. No new X-class instruction allocation is made here.

## 2. DATE:29

[DOCMEMO](../../../richards-bcpltape/km10/docmemo), Appendix A.2 lines 364–365 and object header example lines 1522–1523, establishes the historical 11-character date string, e.g. `"  17 JAN 74"`. The length byte and 11 characters occupy three 32-bit words. [DATEMOD](../../../richards-bcpltape/km10/bcpltest/datemod) verifies the undated header pattern and replaces the characters from DATE(). [CG370](../../../richards-bcpltape/bcplib/bcpl/cg), lines 63–79, copies three DATE words directly into the target header. The [bootstrap host shim](../../../bootstrap-toolchain/bootstrap-cambridge/bootstrap-host.bcpl) returns a prepacked EBCDIC undated placeholder.

Restore DATE using MVS TIME and the historical format, including two-digit year. It remains a built-in runtime service, independent of optional BCPLTIME. ICINT20 returns an internal ASCII string and native DATE returns native EBCDIC; localize conversion of interpreted DATE to EBCDIC at the CG370 target boundary. Verify date calculation, length, padding, month/day/year representation and actual header bytes in both textual and binary object paths. Reuse relevant MVS TIME macro evidence from BCPLTIME where appropriate, without requiring its linkage or changing its public interface. Determine buffer lifetime and date-source behavior during implementation.

## 3. WRAPOUTPUT:33

The [compiler master](../../../richards-bcpltape/bcplib/bcpl/bcpl), lines 116–119 and 410–414, calls OLDWRAP := WRAPOUTPUT(TRUE) and later WRAPOUTPUT(OLDWRAP). This establishes a Boolean state-setting function returning the previous state. The bootstrap host shim tracks a flag but does not implement wrapping. Native [BCPLIO](../../../bootstrap-toolchain/asm/bcplio.asm), IOWRAP, instead performs an immediate PUT on BCPALT and does not implement the argument/result contract. [Regression 109](../../../tests/bootstrap/109-wrapoutput-record/source.bcpl) exercises that incompatible no-argument record-boundary behavior.

Restore the historical Boolean interface in both environments. Determine precise wrapping-disabled behavior, initial state and scope from available evidence and focused MVS tests; surviving DOCMEMO does not provide a complete G!33 specification. Explicitly reconcile Regression 109 with the historical interface and retain independent legitimate record-boundary coverage where needed. Do not silently preserve or claim compatibility with the conflicting contract.

## 4. UNRDCH:15 and SKIPREC:26

DOCMEMO lines 295–298 specifies UNRDCH: next RDCH on the same selected stream returns the previous result; READREC is unaffected. Native BCPLIO already maintains independent replay state for parameter, fixed and dynamic streams. Preserve and verify it, including newline, EOF and stream switches. Replace the bootstrap host global replay wrapper with equivalent per-stream behavior in ICINT20. Define misuse and interaction with subsequent record operations during detailed design.

DOCMEMO lines 357–358 specifies SKIPREC as advancing past the current input logical record. Historical [SYN](../../../richards-bcpltape/bcplib/bcpl/syn), lines 883–904, calls it after a top-level period; included streams are closed and the parent restored. The shim reads until logical newline or EOF. Native BCPLMAIN does not currently bind G!26. Implement SKIPREC at the stream level, discarding the remainder of the current record without consuming the next; reconcile pending replay, already-consumed boundaries, EOF, and mixed character/record operations explicitly.

## 5. Verification and disposition

CBR.2 implements and verifies the interpreted services; CBR.4 restores native DATE and SKIPREC, corrects WRAPOUTPUT, and preserves/verifies UNRDCH. Use real BCPL programs on MVS, independent expected record/string bytes and stream fixtures; retain Regression 097/099 intent and reconcile Regression 109. Coordinate mixed character/record I/O with CBR.3. Retire bootstrap-host.bcpl only after every required replacement is verified, as required by CBR.8. No actual target execution, runtime code change, new X-class allocation, installation or promotion is authorized by this record.
