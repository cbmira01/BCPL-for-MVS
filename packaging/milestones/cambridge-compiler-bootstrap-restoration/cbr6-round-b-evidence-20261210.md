# CBR.6 — Round B evidence: floating literals through FLTOP (X46)

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**March** — CBR.6 — Floating-Point Restoration ([opening](cbr6-opening-20261209.md), [helper ABI](cbr6-float-helper-abi-20261209.md), [round A2](cbr6-round-a2-evidence-20261209.md))

**Status** — Evidence record. Round B PASS at its stated scope. Not an acceptance of CBR.6.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; target output reported by the owner

## What ran

`tools/checks/run-cbr6-literals --rebuild-cg370` at `main` revision `8e271aeb` (PR 13). Job 2493 (`CBR5CG`) rebuilt the private candidate (CGA, CGB, CGD, CGE and the helper LEX unit); all 15 steps RC 0000. Job 2494 (`CBR6LIT`) ran the compiler with the X46 patch assembled into the private ICINT20 and the G!311 wrapper added to the INTIN. It compiled the literal fixture through textual CODE and direct SYSGO, linked and ran both, and compiled five bad literals.

## Owner-reported target evidence (job 2494)

| Item | Result |
| --- | --- |
| Steps | ASM, LKED, T1, D1, AS1, LT1, RT1, LD1, RD1 RC 0000; E1 to E5 RC 0008; assembler statements flagged 0, severity 0 |
| Literals, textual CODE | 59 of 59 VAL literals match the host model bit for bit; completion marker seen |
| Literals, direct SYSGO | 59 of 59 match; marker seen |
| Paths compared | Textual and direct literal words identical |
| Bad literals | `1.0E80`, `1.0E400`, `1.5E `, `1.0E-400` and a 79-character fraction each gave "Error in number" and RC 0008, no ABEND |
| Report-only (above 2^31) | `3000000000.0` native C84D2FA1 and `4294967296.5` native 40800000, equal to the model |

The first assembly of the X46 fragment succeeded with no flagged statements.

## Checker false positive

The checker printed `FAIL abnormal termination text` for one line, an assembler-listing comment in the ICINT20 source (`59 *  STORAGE; DUMP THE TRACE AND RETURN CODE -2 INSTEAD OF S0C4.`). It is prose from the interpreter source, not an abend; every step RC and every record is clean. The checker now ignores numbered listing-comment lines and still flags `ABEND`, `S0Cn` and `SYSTEM COMPLETION CODE` elsewhere. The correction was tested offline on the quoted line and on real abend text; the saved report can be replayed with `--replay` without MVS. The job's recorded outcome stays as printed (checker FAIL, all target results clean).

## What this establishes

- READFLOAT with FLTOP converts the 59 tested literals exactly as the model predicts on both generation paths, including exponent forms, zero forms, values near 2^24 and the representable limits, and flushes of too-small values to zero.
- Out-of-range, malformed and overflowing literals are rejected with the historical message 33 and a nonzero but non-abend return code.

## What it does not establish

- The default compiler still has the fatal READFLOAT stub. Nothing was installed or promoted; the stub is to be removed only after the owner accepts the replacement.
- Literals used inside the real compiler build (CBR.8) and inside floating-point source beyond the fixture are untested.
- The two literals above 2^31 are report-only: they show the helper agrees with the model, but the historical intent for them is undetermined.
- `PUTFW(#XAAAAAAAA)` remains flagged for CBR.7.

## Revision notes

None.
