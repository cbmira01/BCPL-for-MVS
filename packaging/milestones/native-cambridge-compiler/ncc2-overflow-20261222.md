# NCC.2 — Controlled overflow and rejected entry counting

**Status** — Accepted by the owner on 22 December 2026. NCC.2 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-22, owner direction recorded below

Following owner acceptance of [normal entry checks](ncc2-entries-20261222.md),
continue the [NCC.2 comparison matrix](ncc2-opening-20261220.md).
Preserve the compiler interface and Core Runtime. No installation.

| Job | Generator text / direct | REFUSED inline words at entry |
| --- | --- | --- |
| NC2OVC | /CLN/ and /C/ | Frame at +8 |
| NC2OVCK | /CKLN/ and /CK/ | Count at +8, frame at +12 |

## Independent expectations

The [BCPL application](../../../native-cambridge-compiler/tests/ncc2/overflow.bcpl)
declares REFUSED before START. The [assembler caller](../../../native-cambridge-compiler/tests/ncc2/overflow.asm)
is the private IEWL entry for each of the four application links. It checks
the REFUSED name, zero-argument STM and C or CK service at the first
procedure (+0034). It checks the initial CK counter for zero. Following
the CBR.7 round B huge-frame case, it sets only the in-memory frame word
to X'40000000', a positive aligned byte size exceeding the root stack.
Keep original CODE and object decks intact. Check their unmodified frame
and instruction bytes and exclude overlapping relocations on replay.

START checks the in-memory words and prints NC2 C ARMED or NC2 CK ARMED ZERO
before calling REFUSED once. Expect exactly one STACK OVERFLOW after that
marker, no rejected body and no continuation. BCPLMAIN STKOVFL uses IOREPL
and FINIMPL. The caller requires a zero return and restored R13. It checks
the oversized word again and, for CK, demands the rejected call changed
the count from zero to one. IOSEL(1) must return 8 after IOFIN closes the
primary stream. A failed caller assertion returns 16. Failure STOP codes
72–75 must never appear. Neither RC 0 alone nor the absence of an ABEND
is sufficient.

Count order uses two kinds of evidence. The deck builder checks the
actual BCPLMAIN input for SYSSTKC dispatch and STKCIMP load, add one,
store, advance and branch to STKIMPL. The target caller reads the counter
after return. This is not a timed trace. Stream closure and return linkage
do not independently measure storage reclamation.

## Operation

Run tools/checks/run-ncc2-overflow without arguments for templates or
with --check to verify the JOB 606 image and generate the private plans.
Only an authorized --run submits NC2OVC and NC2OVCK, once each in order.
Each job expects 69 zero step codes and zero assembler flags and severity.
Require all four execution observations, link maps, CODE and object
comparisons, raw difference reviews and relocation checks. Preserve the
reported workarea on any failure and investigate before resubmission.

Agent passed 66 offline NCC.2 tests and both placeholder templates.
The missing private image correctly stopped --check in the agent workspace.
The operator subsequently completed private preflight and execution.

## Operator verification and acceptance — 22 December 2026

The owner accepted NC2OVC JOB 622 and NC2OVCK JOB 623 on a8ff6cfe.
Retain `workarea/ncc2-overflow-5jhj03bb`. All 66 tests and the JOB 606
image check passed. Both jobs completed 69 steps at RC 0000 with no
flagged statements and severity zero. Panel RC 0.

All eight executions passed controlled rejection, caller return and
primary stream inactivity. REFUSED at +0034 had an original 40-byte
frame. All four CK observations showed 0 to 1. Together with the
STKCIMP source order guard this satisfies the rejected-entry check
within the evidence limits above.

IT/NT and ID/ND matched exactly in each job. Both cross-path pairs
had 85 raw differences each, comprising 44 ID, 19 IFOX ID/date, 17
RLD packing, 3 ER length and 2 RX bytes. NC2LIMIT TXT +05/+06 and
the same relocated offsets were the reviewed prefix load
584F000C versus 5840F00C. No unexplained difference or new exception.

## Revision notes

- 2026-12-22 — ChatGPT Codex (GPT-6) recorded owner acceptance of JOBs 622–623.
