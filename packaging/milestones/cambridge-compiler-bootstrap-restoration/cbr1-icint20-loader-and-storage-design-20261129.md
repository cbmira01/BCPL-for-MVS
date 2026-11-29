# CBR.1 — ICINT20 loader and storage design

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.1 — ICINT20 and Word Representation  
**Date:** 29 November 2026 EST  
**Review baseline:** `275db96d1b0b36788b17bc53dd2fe60e2f589fd6`  
**Status:** Owner authorized commitment and continuation; candidate design, not target acceptance.

The owner directed “Commit, proceed CBR1” following the loader design discussion. Apply the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md), [ICINT20 bootstrap architecture](cbr0-icint20-bootstrap-architecture-20261128.md), [completion contract](cbr1-opening-and-icint20-completion-contract-20261129.md), [candidate isolation](cbr0-candidate-isolation-architecture-20261129.md), [independent verification](cbr0-independent-verification-strategy-20261129.md) and [X-class registry](../../architecture/intcode-x-class-instruction-registry.md). The refinements below are delegated implementation-design choices, not individually quoted owner approvals.

## Storage invariants

Source: [ICINT19](../../../mr10-kit-compiler/asm/icintv19.asm), blob da1b3241c01c2704e0ca017b84fe0d159ecd299c. Retain fullword storage, word pointers, internal ASCII, existing instruction encoding and X1–X37. Character packing changes from two low-halfword bytes to four bytes MSB first.

- Initially LABVCNT=501, GLOBCNT=700, PROGCNT=40001, with lengths=count*4. Final capacity needs measured headroom; no runtime sizing.
- Separate conditional GETMAIN allocations; initialize ownership and global/loader state explicitly. Check acquisition, alignment and addressability; release only acquired storage at original address and length. No invented global assignments.
- Compute half-open program and global word-address extents once. Derive bounds and reports from constants and actual extents. G!54 is first free word after loading; G!55 is exclusive program end.
- P advances when a word is allocated; CP=0 indicates no partial word, CP=24,16,8 after one, two, three bytes. STC allocates a zero word through STW, then inserts bytes high to low. Remaining bytes stay zero. Label, instruction, D/DL and Z align the next C; G occupies no program word and does not itself reset historical packing state. Preserve dollar, whitespace and slash continuation grammar.
- STW checks capacity before writing; reserve full width of multiword instructions before mutation. STC updates only an allocated word. Check startup frame space before execution.

## Loader and relocation

Historical authority: [INTCODE specification](../../../richards-bcpltape/mr10/text/intcode), [bootstrap description](../../../richards-bcpltape/mr10/text/bstrbcpl). Preserve FSHIFT=13, IBIT/PBIT/GBIT/DBIT, 9-bit short operand and fullword long operands. Validate C 0..255 and signed decimal D/immediates -2147483648..2147483647, require digits, prevent overflow before accumulation; investigate any actual generated-deck unsigned convention before incompatible rejection. Reject unknown tokens, missing operands, malformed G syntax. Check G indices 0..699 before GUSED/global access, including relevant execution decode; symbolic global-modified operands require effective-index validation. Do not redefine flag combinations casually.

Historical labels 1..500; initially retain allocated slot 0 as ICINT19 compatibility qualification. Reject negative/>500, duplicate definitions within segment, unresolved references at Z and final EOF. Preserve in-place relocation (negative known word address, positive unresolved host byte address, zero unset). Check each fixup destination for alignment and membership in loaded program or global allocation, bound chain traversal, and prevent overwriting pending global fixups or creating cycles. Resolved reassignment is not silently forbidden. A label may designate next free word; storage access still requires valid extent. No execution after rejected load. Loader exhaustion and malformed input are INTERPRETER/LOAD RC12.

## Critical execution and host checks

OP1: validate destination in actual program/global extent before converting, preserve writable program data. OP6: check current P, nonnegative frame displacement, overflow and both linkage words before writing, preserve startup INITCODE. X35: check both source links, nonnegative B, P+B+1 and four destination words before mutation; preserve registry semantics. X36/X37: direct IC/STC on checked byte address 4*S+I, unsigned GETBYTE, low eight bits of PUTBYTE; allow crossing word boundaries within originating allocation, validate X37 P+4 read. Initially reject negative offsets rather than permit ICINT19 logical-shift wrapping; actual historical compatibility remains a verification question.

STRING37: only X28/X29 call it; MAKENAME accepts 1..8 characters. Reject zero or >8 with recoverable service result zero before copying; out-of-storage source address is detected interpreter failure. Validate full source span, preserve ASCII-to-EBCDIC host conversion. Member syntax belongs to CBR.2. MAPSTORE: correct obsolete 19998 extent, require all three inspected words fit, retain bounded/decreasing frame scan and avoid uninitialized frames. If fetch checks are implemented, account for static INITCODE outside PROGVEC. No comprehensive memory-safety claim.

Follow [completion contract](cbr1-opening-and-icint20-completion-contract-20261129.md) with origin, phase, reason and result separate, normalized RC and ownership-aware cleanup. Preserve useful trace and actual JES abends. Ensure terminal output is captured even on pre-execution failures. Do not modify ICINT19 or MR10 tooling behavior.

## Candidate and verification

Separate ICINT20 source/entry/load identity under Cambridge subsystem; initial source-selected private IFOX/IEWL/GO with existing [run-intcode](../../../tools/mr10/run-intcode) temporary &&OBJSET/&&GOSET. Existing results extraction expects execution banner; retain full JES evidence. ICINT19 uses three permanent base registers covering nominal 12 KiB; actual IFOX macro expansion, displacement and literal pools must be checked. Add explicit USING/local bases if justified. No implicit fallback, installed changes or promotion.

Start with [independent INTCODE fixtures](../../../cambridge-compiler/tests/icint20/README.md) without BLIBI/ICLIB. Extend to length 255, exact allocation and stack boundaries, recursion/APTOVEC, STRING37, MAPSTORE above old extent, all signed completion cases and controlled host failures. Verify independent expected words and bytes, IFOX/IEWL and actual GO RC/SYSPRINT, not just self-consistent results. Preserve ICINT13 negative X38 probe and separate MR10 smoke/regression.

Direct Git actually retested this turn: RC128, github.com DNS resolution failure. Authenticated GitHub works; no resolver change. Separately named charter remains unlocated; full semantic reconciliation of 2016 representation matches, final capacity, target evidence and full library restoration remain open. No MVS submission, allocation, installation or promotion claimed.
