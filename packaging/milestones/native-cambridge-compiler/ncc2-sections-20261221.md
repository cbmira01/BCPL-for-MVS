# NCC.2 — Linked sections and NEEDS

**Status** — JOB 611 PASS, accepted by the owner on 22 December 2026. NCC.2 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-21, owner direction recorded below

The owner directed continuation and authorized commit and push on base
f9659fb6aa0b59d65f255cd25c67261d1294fa40. The [opening](ncc2-opening-20261220.md)
governs. The operator subsequently authorized one submission.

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

## JOB 611 — operator evidence

Revision 0614297c69960d021139acd188e0c4c3b56c093a, 21 December 2026,
21:12:47–21:13:38 MVS time. Retained under
`workarea/ncc2-sections-4ju3nv89/NC2SECTS`. The operator passed 38
offline tests and the JOB 606 image check. All 84 steps returned zero,
with zero flagged statements and severity zero. CPU 47.53 s, SRB 0.50 s.
Campaign RC=0. All four runs passed the two G!600 calls, export checks,
dependency checks, map checks and execution marker.

| Section | CODE cards | Object cards per path | ER length | NEEDS ER length | Card ID | RX | IFOX ID/date | Total per cross-path pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NC2CALLR | 70 | 7 | 3 | 3 | 28 | 2 | 19 | 55 |
| NC2MATHX | 34 | 5 | 3 | 0 | 20 | 2 | 19 | 44 |

For each section CODE matched byte for byte. Object differences were zero
for IT–NT and ID–ND. IT–ID and NT–ND produced identical lists with zero
unexplained bytes. Before and after relocation only +05 and +06 differ
(4F 00 versus 40 F0 in the equivalent RX load at +04).
No further diagnostic run is needed.

| Section | Matching artifacts | SHA-256 |
| --- | --- | --- |
| NC2CALLR | SRCIT, SRCNT | 8c81ced18a3570d43da821ce660f15d27f29c62a83e53789510d1ec16819d5a0 |
| NC2CALLR | OBJIT, OBJNT | c0a0e544145ab3f4d8e8783dead2575cea50a90d81fa1fc4f66a382123ded45a |
| NC2CALLR | OBJID, OBJND | d6c9a2696c219330114e89b213703e328d3dffbf59173ccc1663416ca54363d8 |
| NC2MATHX | SRCHIT, SRCHNT | 7aa714fe273732040bdf9fdf503d6dc0f3ad817ba5948eb8c22d3f080a8464c5 |
| NC2MATHX | OBJHIT, OBJHNT | 175430b18feea3077559407e67e9147ef5c813848b691d7537a26eab9b65f108 |
| NC2MATHX | OBJHID, OBJHND | f77efafb9b28c8c737c2501bb390387235ff923d0c5a8197a406acb7227e3f92 |

## Revision notes

- 2026-12-21 — ChatGPT Codex (GPT-6) recorded JOB 611 and automatic review.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded NC2SECTS acceptance.
