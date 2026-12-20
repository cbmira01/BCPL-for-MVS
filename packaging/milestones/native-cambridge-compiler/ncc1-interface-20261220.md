# NCC.1 — Native compiler interface cases

**Status** — Prepared offline. Await owner authorization for one NC1IFACE job.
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
No NC1IFACE target evidence yet.
