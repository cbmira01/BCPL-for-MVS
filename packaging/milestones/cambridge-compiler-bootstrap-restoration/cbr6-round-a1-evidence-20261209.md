# CBR.6 — Round A1 evidence: floating-point oracle probe

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**March** — CBR.6 — Floating-Point Restoration ([opening](cbr6-opening-20261209.md), [design note](cbr6-design-note-20261209.md))

**Status** — Evidence record. Round A1 PASS at its stated scope. Not an acceptance of CBR.6.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 9 December 2026; target output reported by the owner

## What ran

`tools/checks/run-cbr6-probe` assembled, link-edited and ran [`fpprobe.asm`](../../../cambridge-compiler/tests/cbr6/fpprobe.asm) on the owner's bench at repository revision `518407e` (`main` after PR 9). The probe executes the exact CG370 FLOAT and FIX instruction sequences (`cg` lines 1694 to 1722) and short `AE`, `SE`, `ME`, `DE`, `CE`, `LCER` and `LPER` operations on a table of operands, printing every result as hexadecimal. The independent host model [`cbr6_hfp.py`](../../../tools/checks/cbr6_hfp.py) predicted every record before the run; it uses only integer arithmetic and has no dependency on CG370 or on any helper.

## Owner-reported target evidence

| Item | Result |
| --- | --- |
| Job | JES job 2488, `CBR6PRB`, 9 December 2026 |
| Steps | ASM (IFOX00) RC 0000, LKED (IEWL) RC 0000, GO RC 0000; assembler statements flagged 0, highest severity 0 |
| Records | 1,495 expected, 1,495 found |
| Match to model | ABS 17/17, ADD 289/289, CMP 289/289, DIV 272/272, FIX 17/17, FLT 16/16, MUL 289/289, NEG 17/17, SUB 289/289 |

## Agent-checked evidence

Before the run: the model's self-test passed with hand-verified values (for example FLOAT 65535 = X'44FFFF00', 1/3 = X'40555555', FIX(-2.5) = X'FFFFFFFE'), and the JCL was prepared offline. The model and the probe were written from the Principles of Operation rules and the CG370 source, not from CG370 output.

## What this establishes

- The host model reproduces the hardware for every tested operand pair. It is a validated oracle for round A2 and later literal-conversion expectations, within the scope below.
- **FIX truncates toward zero** on this target for the tested values: FIX(2.5) = 2, FIX(-2.5) = -2, FIX(-0.5) = 0, FIX(0.99999) = 0. The design note's first reading, that FIX floors, was wrong and is corrected there.
- The CGFLOAT sequence converts the tested integers, including 2^24 + 1, 2^31 - 1 and -2^31, with truncation to short precision as the model predicts (FLOAT 16777217 stores X'47100000').
- Large FIX inputs wrap silently as the model predicts (FIX of 2^31 gives X'80000000', of 2^32 gives 0). No range check exists in the historical sequence.
- `LCER` of true zero gives X'80000000' (negative zero), as the model predicts. Comparisons involving negative zero were not in the table, so that case is untested.

## What it does not establish

- Nothing here exercised CG370 output, native BCPL code, either generation path, procedure interfaces or storage classes. Round A2 covers those.
- The `FWSP` workspace alignment in generated code is untested. A static reading shows the BCPLMAIN save area `MSVSAVE` (18 fullwords) is preceded only by `DS 0F`, followed by 11 reserved fullwords, and that `FWSP = 96` falls inside that reserved range (offsets 72 to 115, before `MSVLOAD` at 116), so a data overlap is not indicated. Doubleword alignment of R13 plus 96 is not guaranteed by the source and depends on the linked layout. A2 will show whether `AD`/`STD` at that address run.
- Exponent overflow and underflow, divide by zero and unnormalized operands were deliberately kept out of the table, so those behaviors remain untested.
- Literal conversion (READFLOAT) is not touched.

## Revision notes

None.
