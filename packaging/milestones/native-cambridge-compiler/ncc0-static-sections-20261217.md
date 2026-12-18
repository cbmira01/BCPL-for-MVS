# NCC.0 — Static registration of BCPL sections

**Status** — Owner approved the section table design and D4 object comparison rules on 17 December 2026. Target verification remains pending.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-17; owner direction/approval recorded below

Following the [shared Core Runtime review](ncc0-core-runtime-20261217.md), the owner approved a link-selected section address table for ordinary native programs and the Native Cambridge Compiler. Shared BCPLMAIN initializes the globals of the listed sections. Preserve single-section behavior, keep extension registration independent and prove cross-section calls with a small application before CBRCOMP. No allocation, implementation or target operation follows from this record.

## Approved linkage design

Use the existing entry prefix to identify the primary section. Include only additional sections in the table. Link a zero-entry table for a single-section program and a populated table otherwise. This approach preserves the entry convention and requires updating link procedures for the new runtime. Keep the old BOOT_OBJ procedures intact. Supply the table as simple relocatable assembly with explicit external references, begin/end symbols and one fullword address per section. Derive count from the bounds. Do not assume adjacent sections or depend on link order. Keep the table out of BCPLREG and the library out of the table.

The approved compiler table body is represented by the following assembler fragment, with external symbols declared separately.

```asm
         DC    A(SYN,LEX,TRNA,TRNB)
         DC    A(CGA,CGB,CGC,CGD,CGE)
```

The nine addresses occupy 36 bytes. Require IEWL to resolve every reference and verify the map before execution. One table cannot detect an omitted dependency by itself. Compare the table with the intended section inventory and check required exports explicitly.

## Source evidence and checks

[CG370](../../../richards-bcpltape/bcplib/bcpl/cg) generates an end displacement at byte 10 in each prefix. CGGLOBAL emits a sentinel followed by offset/address pairs. [BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) currently scans the entry trailer and imports BLIB separately. Keep the entry base and end for G!52 and G!53. Use separate scan state for each additional section.

Source witnesses checked at 8fc86a60 against the master and SYNHDR, TRNHDR and CGHDR. These are definitions to verify against generated trailers and live addresses, not evidence of binding.

| Section | Routine | Global |
| --- | --- | ---: |
| BCPL | COMPILE | 1 |
| SYN | FORMTREE | 150 |
| LEX | NEXTSYMB | 120 |
| TRNA | COMPILEAE | 245 |
| TRNB | JUMPCOND | 220 |
| CGA | CODEGEN | 390 |
| CGB | CGSWITCH | 500 |
| CGC | CGBYTEAP | 529 |
| CGD | WRCARD | 645 |
| CGE | MOVETOANYCR | 581 |

Validate bounds, alignment, unique section addresses, positive end displacements, bounded backward scans, sentinel and global offsets within the vector. Reject duplicate exported slots before START. Repeated header declarations alone do not install code. Require the entry to supply G!1. Preserve existing cleanup on rejection. Review any intentional overlaps before imposing new checks on legacy images.

Import application sections before the selected library. Verify G!3 and G!112 per the shared runtime decision. Check final values after Core Runtime bindings and optional registration. In particular, G!150 must still address SYN and G!390 must address CGA before COMPILE tests for overlays. G!310 remains DEBUGINT.

## Proposed evidence sequence

1. Compare decoded exports from IFOX and direct objects with independent section and routine expectations. Verify every export, including compiler ABORT, beyond the ten witnesses.
2. Baseline with an empty table, then one START calling a routine in a second section through an approved test slot. Reverse the physical order and require identical output. The [CBR.5 bridge](../../../tools/checks/run-cbr5-static) runs separate entries and cannot establish this result.
3. Exercise unresolved external, duplicate section, competing exports, invalid offset and missing sentinel separately. Require link failure or controlled startup rejection at the expected boundary. Demonstrate that START never runs on a rejected image.
4. Repeat with the two library selections and identical runtime objects. Establish actual compiler bindings and no overlay request only after NCC.1 opens and target work is authorized.

## D4 — Approved fixed-point object comparison

CG370 writes three DATE words after the BCPLMAIN address, at section offsets 16 through 27. A change of date can change object bytes before link-edit. The owner requires identical verified date inputs for stage 1 and stage 2. Preserve the original dated FB80 decks and compare every byte in record order, including the date. Do not mask or normalize any field. A date mismatch invalidates the comparison and cannot establish convergence. With matched inputs, any unequal byte fails the object criterion.

Keep sources, headers, options and build path fixed. Report the first differing member, record and byte. This decision does not authorize a clock change, a DATE override or an exception for load module differences. Link-edit variance and the comparison with bootstrap-built objects remain separate D4 questions.
