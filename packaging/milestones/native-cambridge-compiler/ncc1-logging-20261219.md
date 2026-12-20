# NCC.1 — Batch logging and missing SYSPRINT

**Status** — Private panel passed. NCC.1 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-19. Owner approved the batch fallback and push.

The [DD contract](ncc0-compiler-interface-20261218.md) preserves the
master's missing SYSPRINT exit. The [controlled ABORT jobs](ncc1-diagnostics-20261219.md)
had SYSPRINT. This batch addresses the other path.

BCPLIO checks allocation through DDVERIFY before OPEN, then checks the
DCB open flag. An absent primary leaves OUTPUT() and the SYSPRINT
lookup zero. Character writes with no selected destination return
without PUT. ENDWRITE returns to zero if the primary is absent.
IOFIN still closes alternate output and drains dynamic descriptors.
A present but unusable DD can still fail in MVS OPEN.

BCPLMAIN installs G!36 FINDLOG and G!37 WRITETOLOG. BCPLSECT reserves
both. No alternative log stream is configured, so FINDLOG returns zero.
WRITETOLOG uses the WTO service directly (SVC 35) with a four-byte
header and up to 126 EBCDIC bytes per message. Empty text does nothing.
This batch reconstruction does not establish the historical log device.
Messages can reach the operator console. Use only public diagnostics.

## Private panel

Run `tools/checks/run-ncc1-logging` for preparation. Only --run submits,
after separate approval. Preserve reports for --replay. All five jobs
use the same private runtime and COMPBLIB, preserving the build DDs.
The probe includes the master's missing-DD test and its ABORT routine.
It calls STANDARDABORT directly in the library case.

| Job | RTEST DDs and evidence | RTEST RC |
| --- | --- | ---: |
| NC1LOGP | SYSPRINT retains buffered text across a control WTO | 0 |
| NC1LOGM | No SYSPRINT, BCPL COMPILER NEEDS SYSPRINT | 8 |
| NC1LOGC | No SYSPRINT, BCPL compiler requires SYSPRINT | 16 |
| NC1LOGF | No SYSPRINT, FATAL ERROR IN BCPL, NO SYSPRINT | 100 |
| NC1LOGA | No SYSPRINT, REPORT flushes on ENDWRITE and BCPALT on FINISH | 0 |

Require the other 11 steps per job to return zero. Check compiler
codes, link maps, marked output and JES messages. Inspect retained
evidence before retrying if console routing or JES formatting differs.
The panel does not run CBRCOMP, exercise automatic ABEND recovery or
install objects. Compiler bindings, F parsing, timing, stack and
coroutine measurements, PARM boundary and compilation remain open.

The agent checked five decks and ran 27 offline NCC.1 tests, including
synthetic receipts.

## Owner-reported MVS results

The owner approved and ran the five logging jobs at
`d79ef77a39b79b5688ad34d2c726af48aa8e612d`. Reports on Morkies remain under
`workarea/ncc1-logging-asda0wx6`. JES printed 20 DEC 26,
02.03.12 through 02.03.37. The agent checked the supplied transcript
against the expected steps and messages without replaying the spool.

| JOB | Probe | Observed evidence | RTEST RC |
| --- | --- | --- | ---: |
| 583 | NC1LOGP | NCC1 WTO CONTROL and NCC1 PRIMARY PRESERVED | 0 |
| 584 | NC1LOGM | BCPL COMPILER NEEDS SYSPRINT | 8 |
| 585 | NC1LOGC | BCPL compiler requires SYSPRINT | 16 |
| 586 | NC1LOGF | FATAL ERROR IN BCPL, NO SYSPRINT | 100 |
| 587 | NC1LOGA | NCC1 ALT CLOSED and NCC1 ALT FINISH, no WTO | 0 |

All five runner verdicts passed. The transcript accounts for 57 zero
and three expected nonzero results across 60 steps. All assembler
summaries reported zero flagged statements and severity zero. Panel
RC 0. This verifies the short messages exercised with a present or
absent DD. Longer segmented messages and allocated but unusable DDs
remain outside this evidence. CBRCOMP has not executed.

## Revision notes

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded the owner-approved MVS results.
