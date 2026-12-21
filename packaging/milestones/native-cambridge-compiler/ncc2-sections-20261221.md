# NCC.2 — Linked sections and NEEDS

**Status** — Prepared for separate JES authorization. NCC.2 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-21, owner direction recorded below

The owner directed continuation and authorized commit and push on base
f9659fb6aa0b59d65f255cd25c67261d1294fa40. The [opening](ncc2-opening-20261220.md)
governs. No new target results or acceptance claimed.

## Private NC2SECTS

One 84-step job uses the digest-checked JOB 606 image. Each of IT, ID, NT
and ND compiles NC2CALLR and NC2MATHX separately. Link each matched pair
in caller, helper, section table, BLIB and shared runtime order. The entry
is NC2CALLR. Only NC2MATHX appears in the additional section table.
This exercises two linked sections, not multiple sections in one input stream.

Check both CSECT names and EXTRN listings. The caller declares NEEDS
"NC2MATHX" after SECTION. Require the extra ER without a relocation to
that symbol in the caller. The section table supplies its address.
Require START at G!1 and NEXTVAL at G!600 in the respective export trailers.
The helper computes 3x+1. Inputs 7 and −3 must return 22 and −8 or
STOP(71) and STOP(72) identify the failure. Require NC2 SECTIONS PASS
once in each execution, matching IEWL lengths and no unresolved references.

Retain twelve FB80 files in the job directory. H after SRC or OBJ identifies
the helper. Four raw JSON comparisons for the caller remain in that directory,
with four more under NC2MATHX. Apply the same section and relocation checks
to both. For the caller, recognize blanks versus zero in ESD columns 62–64
only for the third entry naming the NC2MATHX ER. Report unknowns and
preserve all evidence before considering a retry.

## Offline verification

38 NCC.2 tests passed, including synthetic paired reports, a missing ER
and a wrong G!601 export. With placeholder INTIN the private template
passed layout checks. The shared generator produced unchanged pre-staging
decks and plans for NCCEMPTY, NC2WORDS, NC2FLOAT and NC2STORE.
The operator must separately authorize the single submission using
`tools/checks/run-ncc2-sections --run`.
