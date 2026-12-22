# NCC.2 — Procedure entries and checked frames

**Status** — Normal entries accepted by the owner on 22 December 2026. NCC.2 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-22, owner direction recorded below

The owner approved continuing NCC.2 after accepting compiler generation.
The [NCC.0 interface](ncc0-compiler-interface-20261218.md) and both
BCPL drivers select STKCKING for C and CALLCOUNTING for K. See CGSAVE,
GENSTKCK1 and GENSTKCK2 in the [native source](../../../native-cambridge-compiler/source/cg)
and S.COUNT, S.STKCK and S.STKCKCOUNT in [BCPLMAIN](../../../core-runtime/asm/bcplmain.asm).

## Normal entry campaign

The [BCPL fixture](../../../native-cambridge-compiler/tests/ncc2/entries.bcpl)
calls ADVANCE once for each of 1, 2, 3, 4 and checks the sum 10.
START has already run once at the first observation. ADVANCE has yet to
run. The four additions give four ADVANCE entries. No P option is used.

| Job | IT and NT | ID and ND | BAL R14 via R11 | Inline words |
| --- | --- | --- | --- | --- |
| NC2CHK | /CLN/ | /C/ | 45EB003C | Frame bytes |
| NC2COUNT | /KLN/ | /K/ | 45EB0014 | Count |
| NC2BOTH | /CKLN/ | /CK/ | 45EB0050 | Count then frame bytes |

The save area has three words. With zero and two arguments CGSAVE saves
R4 through R6 and R4 through R8 respectively. START has three further
locals alive across calls and needs at least (6+7)*4 bytes. ADVANCE needs
at least (3+2)*4 bytes. Require aligned frame values within the ordinary
root extent. Cross-check both CODE frame labels and EQU values against all
four objects and the executing program. Require zero initial counter words,
then START/ADVANCE counts 1/0 and 1/4. Function values are byte addresses,
so the fixture shifts by two as in BLIB WRITEARG. Require no relocation
overlapping the instructions or inline words.

## Operation and evidence

Run tools/checks/run-ncc2-entries without arguments for placeholder decks
or with --check for the retained JOB 606 image and actual plan hashes.
Only an explicitly authorized --run submits the three private jobs in
table order. Each uses the existing NCC.2 four-path application procedure
and independent links. Expect all 68 steps per job RC 0000, assembler
severity zero and no flagged statements. Keep the private reports,
CODE, objects and raw difference reviews under workarea. On failure,
inspect that job and the retained evidence before considering a retry.

Agent verification on 22 December passed 61 offline NCC.2 tests, three
68-step placeholder plans and four 86-step compiler placeholder plans.
The operator subsequently verified the JOB 606 image and ran all three jobs.
Normal returns cannot establish controlled overflow or prove that CK
counts an entry rejected by the stack check. Those cases remain open,
as do P/CP, permanent registration and final difference review.

## Owner acceptance — 22 December 2026

The operator ran 3c58dda1 with 61 passing tests. Retain
`workarea/ncc2-entries-bs5mjdtp`. All 204 steps returned 0000 with
zero flagged statements and severity zero. Panel RC 0. All twelve
executions produced sum 10. START at +0034 saved R4 through R6.
ADVANCE saved R4 through R8.

| Job | ADVANCE offset | START / ADVANCE frame bytes | Counts before → after |
| --- | --- | --- | --- |
| NC2CHK 619 | +0148 | 56 / 28 | No counters |
| NC2COUNT 620 | +014C | No frame words | 1 / 0 → 1 / 4 |
| NC2BOTH 621 | +014C | 56 / 28 | 1 / 0 → 1 / 4 |

All four arms matched the expected service and inline words above.
IT/NT and ID/ND objects matched byte for byte. Each IT/ID and NT/ND
comparison had 89 differing bytes, comprising ER length 3, card IDs 48,
RX 2, RLD packing 17 and IFOX ID/date 19. No unexplained differences
or new comparison dispositions. Acceptance covers normal entry only.

## Revision notes

- 2026-12-22 — ChatGPT Codex (GPT-6) recorded owner acceptance of JOBs 619–621.
