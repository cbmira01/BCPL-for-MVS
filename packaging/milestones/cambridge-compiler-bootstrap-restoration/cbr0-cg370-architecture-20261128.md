# CBR.0 — CG370 sections, dependencies and object generation architecture

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 28 November 2026 EST  
**Review baseline:** `a6d8b82f3c5afbddb4735371b19a9b0b04d2b391`  
**Status:** Owner-approved architecture; implementation remains gated in CBR.5 and CBR.8.

## 1. Scope and recovered processing

Refines decisions 3, 11 and 16 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md), the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md), [source-demotion inventory](cbr0-source-demotion-inventory-20261128.md) and [record-I/O architecture](cbr0-record-io-architecture-20261128.md).

Historical [SYN](../../../richards-bcpltape/bcplib/bcpl/syn), lines 123–144, parses SECTION and NEEDS into the tree. [TRN](../../../richards-bcpltape/bcplib/bcpl/trn), lines 106–112 and 1010–1018, emits the corresponding OCODE operators and string operands using CHARCODE. [CG370](../../../richards-bcpltape/bcplib/bcpl/cg), CGSTART and CGNEEDS (lines 893–966), establishes a named CSECT or unnamed private code, implicitly declares BCPLMAIN and processes further NEEDS entries. GENDCAX/XREF (lines 2223–2236, 877–891) emit symbolic addresses and record external-reference fixups; DECKOUT (1490–1577) produces ESD, TXT, RLD and END records and optional NAME cards. The [compiler master](../../../richards-bcpltape/bcplib/bcpl/bcpl), COMP loop (265–400), iterates sections through the source stream. [DOCMEMO](../../../richards-bcpltape/km10/docmemo), Appendix B.3, distinguishes named CSECTs from private code.

Preserve and verify this existing historical processing rather than invent new language semantics. A declaration is not necessarily a reference or a proof of successful linkage. Verify generated declarations, actual relocations, linker resolution and diagnostics separately. Reconcile historical limits on names, repeated dependencies and section size against actual compiler and assembler evidence.

## 2. Output paths and options

The historical master defaults DECK and BINING true, LISTING false. In the generator option field L enables listing, N suppresses deck output, M enables NAME cards for named sections; L and N together provide textual output without a binary deck. Preserve the separate CODE DD behavior (an allocated CODE also enables listing; absent CODE falls back to SYSOPT) and distinguish DECK from BINING. Do not assume N disables every internal binary-generation operation. Preserve the historical options rather than reinterpret them as new switches.

Verify textual CODE assembled by IFOX and direct FB80 SYSGO linked by IEWL. For each path independently inspect named/private sections, external symbols, addresses, relocation entries and representative application behavior. Include multiple sections within one source member, missing dependencies, genuine cross-section references or linkage, and NAME cards at approved scope. Equivalent linked application behavior is required; byte identity of independently generated object modules is not a general acceptance condition.

## 3. Representation boundaries

ICINT20 retains internal ASCII; native Cambridge uses EBCDIC. Four-byte packing alone does not establish correct target bytes. Historical CGD constructs the ESD identifier with CARDWORD(2,'E','S','D'): unconverted ASCII produces X'02455344', not the target X'02C5E2C4'. Other target fields include TXT/RLD/END identifiers, padding, sequence digits, CSECT and external names, the module date and other header fields. TRN OUTSTRING already uses CHARCODE, while CGSTART RWD, CW, CGNEEDS, GENDCAX, BINTOX and WRCARD mix host literals and potentially target-encoded operands. Audit the origin and consumption of each field before conversion; avoid double translation. Text emitted through ICINT20 WRCH/WRITEF must be internally appropriate text before host I/O translation. Raw WRITEREC preserves all target bytes. Native compilation must not acquire redundant ASCII conversion. Preserve the established logical newline contract and investigate the historical ASCII option separately.

Establish explicit host-text/target-byte conversion boundaries within the compiler. Verify target byte values independently, including names, date, character/string literals, spaces and sequence fields; compare listings and direct binary object records, not just a successful RC. Reconcile existing CODE370 and PK370 adaptations at the appropriate host/target scope.

## 4. Static build and deferred loader

Historical [MAKEOBJ](../../../richards-bcpltape/bcplib/jcl/makeobj) builds compiler components and COMPBLIB; [MAKELIB](../../../richards-bcpltape/bcplib/jcl/makelib) extracts $LOAD$ from the historical machine-code library and includes it with the compiler root. The original BCPLMAIN assembler body is unavailable. Historical master begins NEEDS "$LOAD$" and includes overlay and LOADGO paths. The approved static construction does not restore dynamic loading, overlays or load-and-go.

Retain a documented static-build adaptation for $LOAD$ wherever necessary, rather than fabricate a loader or silently stub a reachable dependency. Reconcile actual references, globals, load-path exclusion and the static IEWL map in CBR.5/8. Preserve historical source and justified MR10-only splitting/SECTION/NEEDS demotions; remove them only for capable compilation paths and with evidence. CBR.8 constructs and statically links the native compiler; execution of that load module remains excluded.

No implementation, new allocation, MVS submission, installation, promotion or march transition is authorized.
