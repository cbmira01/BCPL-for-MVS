# NCC.1 — Native compiler interface cases

**Status** — PASS on MVS, JOB 601. Owner authorized one NC1IFACE submission.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

After [JOBS 599 and 600](ncc1-first-20261220.md) the owner directed
continuation under the [execution contract](ncc0-execution-contract-20261218.md).
The 51-step job builds one temporary checked CBRCOMP, stages a private
FB80 member and invokes the compiler eight times. No application link
or installation. Listing output falls back to SYSPRINT. No SYSGO DD.

| Step | PARM | RC | Required evidence |
| --- | --- | --- | --- |
| RGET | /LN/ | 0 | GET LIBHDR and HEADERS(NC1HDR), resume SYSIN to compile START using the member's PROBEVALUE, workspace report and success |
| RWARN | K/LN/ | 0 | Unknown first-phase K ignored, successful compilation |
| RINPUT | /LN/ | 8 | NO SYSIN |
| RDECK | / | 8 | NO SYSGO |
| ROPT | /Z/ | 8 | Unknown code-generator option Z |
| RMISS | /LN/ | 8 | Missing HEADERS(NOSUCH) diagnostic and COMPILATION ABORTED |
| RSYNTAX | R1/LN/ | 8 | Syntax error, stop at first report |
| RFSYN | FR1/LN/ | 8 | Same syntax path with F |

All other steps require zero. Expected RC 8 permits the next diagnostic.
The runner checks each step, marker, banner and diagnostic independently.
Syntax STOP(8) does not prove handler selection. Live F binding and
controlled ABORT, overlay evidence and outstanding runtime qualifications
remain for review before closure.

Only `tools/checks/run-ncc1-interface --run` submits. Retain the entire
workarea for --replay and inspect the original job before any retry.
Agent verified deck preparation, 49 passing offline NCC.1 tests and
unchanged NC1FIRST and NC1DIR deck hashes under the same configuration.

## Owner-reported JOB 601

At f47f04ca55596e0ac8b3f6e678fca0c4fb435940 the owner ran NC1IFACE.
JES dated the run 21 DEC 26, 00.10.28 to 00.11.12. Retain
`workarea/ncc1-interface-5_svcxuc` on Morkies. All 51 steps matched.
RGET and RWARN returned 0. RINPUT, RDECK, ROPT, RMISS, RSYNTAX and
RFSYN returned 8. Every diagnostic check above passed. All remaining
steps returned 0. No assembler flags, severity 0, job success with
highest RC 8 and panel RC 0. Both syntax cases followed STOP(8).
See [controlled handler verification](ncc1-handlers-20261220.md).

## Revision notes

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded owner-reported JOB 601.
