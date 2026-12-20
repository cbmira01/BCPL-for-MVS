# NCC.1 — Native compiler handler selection

**Status** — Prepared offline. One private NC1HAND job awaits JES approval.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

The owner directed continuation after [JOB 601](ncc1-interface-20261220.md).
The [execution contract](ncc0-execution-contract-20261218.md) requires
separate evidence for syntax termination and controlled ABORT dispatch.

## One build and two executions

`tools/checks/run-ncc1-handlers` prepares 38 steps. Only --run submits.
The generated BCPL master saves G!3 alongside the existing SAVEABORT
snapshot of G!112. It checks positive, distinct handlers and positive
G!390 with OVERLAYING false. The historical F case and handlers remain
intact. After NCCEMPTY compiles successfully the probe checks OVERLAYING
again, prints both handler addresses and STACKHWM minus STACKBASE,
then calls ABORT(37,0,0,0). STOP(13) catches an unexpected return.
The runner compares addresses within each execution.

| Step | PARM | G!3 after parsing | Required diagnostic | RC |
| --- | --- | --- | --- | --- |
| RCOMP | /LN/ | Original compiler ABORT | User completion code 37, compiler error | 16 |
| RSTD | F/LN/ | Original G!112 STANDARDABORT | STEP ABEND USER CODE 37 and MAPSTORE | 100 |

All other steps require zero. Retain the entire workarea for --replay.
No application link, installation, automatic ABEND or production update.

## Evidence limits

JOB 598 verified the ten section witnesses and live bindings. In the
maintained master the sole runtime assignment to OVERLAYING tests
CODEGEN < 0 and gates the overlay calls. This probe checks that decision
on both paths. It does not trace arbitrary loader calls.
Jobs 599 and 600 reported 11,682 unused words of 13,448. Require the
same report here. It reports TRNUNUSED, not the minimum across phases.
The observed stack high water must exceed the workspace upper bound
and stay below 16,384 usable words. This measurement includes probe
overhead and precedes handler execution. It cannot establish a general
stack limit or full map coverage of other static sections.

Agent verified 51 offline NCC.1 tests, four deck preparations and
identical NC1FIRST, NC1DIR and NC1IFACE decks and plans against f47f04ca.
Target verification remains open.
