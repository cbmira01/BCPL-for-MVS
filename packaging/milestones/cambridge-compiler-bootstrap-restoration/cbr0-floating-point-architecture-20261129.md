# CBR.0 — Floating-point architecture

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 29 November 2026 EST  
**Review baseline:** `8852cc0b867e180336b2b12d8b6b1d71d5fffb29`  
**Status:** Owner-approved architecture; implementation gated in CBR.6; no opcode or global allocation.

## 1. Recovered dependencies

Refines decisions 6–8 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md), the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md) and the [source-demotion inventory](cbr0-source-demotion-inventory-20261128.md).

Historical [SYN/LEX](../../../richards-bcpltape/bcplib/bcpl/syn) recognizes floating literals, operators, comparisons and FLOAT/FIX. READFLOAT (1074–1099) converts the initial integer DECVAL to floating point, accumulates fractional digits using multiplication and addition, parses an optional signed decimal exponent, and scales through repeated multiplication or division by ten. It returns target floating bits through DECVAL as S.NUMBER. [TRN](../../../richards-bcpltape/bcplib/bcpl/trn) LOAD translates floating operators and sends S.NUMBER through the existing numeric constant OCODE path (679–712, 731–734); PUTBYTES/WRBYTE serialize words. [CG370](../../../richards-bcpltape/bcplib/bcpl/cg) already emits native floating-point instructions, allocates floating registers, stores and compares floating values, and implements FLOAT/FIX (343–365, 1251–1261, 1619–1725). [CGHDR](../../../richards-bcpltape/bcplib/bcpl/cghdr) defines the corresponding OCODE and System/370 instruction constants. Presence of these paths is not proof of correct native behavior.

The current [MR10 bootstrap derivative generator](../../../bootstrap-toolchain/bootstrap-cambridge/make-demoted.py), demote_lex_readfloat, replaces the entire READFLOAT body with CAEREPORT(-33). MR10 cannot compile the historical FLOAT and # arithmetic expressions. ICINT19 exposes integer operations, not a floating-point execution ABI.

## 2. Approved restoration architecture

Retain the historical READFLOAT decimal parsing and arithmetic sequence, replacing its floating expressions in the MR10 bootstrap derivative with calls to a narrowly scoped helper implementing signed integer-to-short-hexadecimal-float conversion, floating addition, multiplication and division. Use actual System/370 floating-point instructions, with bit patterns in ordinary 32-bit interpreted words, not IEEE 754 host representations. Determine precise normalization, intermediate precision, rounding/truncation, overflow/underflow and exceptional behavior using native MVS oracles and the historical generated instruction sequences. Do not assume that storing a short result after each helper call necessarily matches the original register-resident expression; verify the correspondence.

Preserve MR10 Kit Compiler, ICINT19, canonical MR10 ICLIB and historical source. Do not introduce full floating language support into MR10 or a speculative general floating INTCODE instruction set. Determine the narrowest suitable helper ABI and linkage during CBR.6, following the [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md) and [Global Number Registry](../../architecture/global-number-registry.md). Any new opcode/global allocation needs collision audit and separate approval. This record allocates none. Do not introduce a dependency on an optional System Extension.

Restore original READFLOAT expressions when the restored interpreter-hosted Cambridge Compiler compiles its own source in CBR.8. Preserve the bootstrap derivative only where the actual compiling host needs it. The constructed native compiler must not depend on interpreted helper entry points. Native compiler execution remains outside this milestone.

## 3. Target ABI and verification

The historical CGFLOAT/CGFIX sequences use FWSP=96 relative to R13, an eight-byte workspace. Reconcile ownership, actual extent, alignment, overlap with current Core Runtime metadata, coroutine context and MVS save-area linkage before executing those sequences. BCPLMAIN establishes MSVSAVE with an ordinary 18-fullword MVS save area followed by historical USERSAVE-compatible storage; verify actual offsets rather than infer safety from allocation alone.

READNUMBER accumulates integer digits before READFLOAT; large mantissas/exponents, malformed exponent syntax and range errors require explicit investigation. Avoid silently accepting wrapped integer accumulators or unbounded exponent processing. Define supported boundary/error behavior separately from historical happy-path semantics.

Verify independently generated MVS short hexadecimal floating bits (e.g. 1.0 = X'41100000'), representative positive/negative/zero and fractional/exponent literals, precision boundaries, arithmetic, comparisons, FLOAT/FIX, assignment and vector/global storage, procedure arguments/results, register pressure and intermediate precision. Check integer OCODE serialization of floating bit patterns and exact target constants in textual CODE and direct binary SYSGO, link and execute representative native programs through both paths. Use native assembler probes and independently expected values rather than a self-consistent compiler/helper round trip. Retain ordinary integer and MR10 regression evidence. Remove the fatal stub only after verified replacement.

No implementation, allocation, MVS submission, installation, promotion or march transition is authorized.
