# NCC.3 — DEBUGINT verification

Prepared by ChatGPT Codex (GPT-6), 23 December 2026 under
[opening D5 and D7](ncc3-opening-20261223.md). Target evidence pending.

[run-ncc3-debugint](../../../tools/checks/run-ncc3-debugint) uses the NCC.1
private execution panel. No arguments prepares offline, --run submits with
separate permission, --replay takes the saved panel directory.

- NC3DEBUG links the [application](../../../native-cambridge-compiler/tests/ncc3/debugint.bcpl)
  with ordinary BLIB and the maintained Core Runtime. FORMTREE at 150 returns
  a witness before and after DEBUGINT calls at 310. Check signed endpoints,
  arguments, locals, vector contents and continuation. While BCPALT is
  selected, expect AB there and P-42Q on primary. Check exact fit at byte 132.
- NC3FULL repeats those checks and predicts a one-byte partial append and
  no append on a full record. Check newline flush and subsequent Z at FINISH.
  These are hypotheses for observation. The panel does not measure private
  IOSTATUS or R15 directly. Retain that distinction for follow-up.
- NC1BOUND reuses the NCC.1 COMPBLIB startup snapshot and 214 export checks
  including SYN FORMTREE and BCPLMAIN DEBUGINT. COMPILE transfer is removed.

Both application jobs compare complete FB132 records and EOF on both DDs
using assembler VCHK. All steps must return zero. The earlier verifier
repair and candidate relocation tests remain separate evidence.
Three isolated tests and two simulated renders passed with substituted
configuration, runtime sources and panel dependencies. No runtime edits.

## Operator evidence at 722721d08335a8096c763bdb0a71eee5087c6903

14 tests and three-deck preflight passed. The owner reported panel RC0 on
23 December, evidence in `workarea/ncc3-debug-sdbto9uu`. All steps RC0,
zero statements flagged and highest assembler severity zero for each job.

| JOB | JES interval | Result |
| --- | --- | --- |
| 657 NC3DEBUG | 16.58.26–16.58.30 | PASS. Signed endpoints, primary P-42Q and alternate AB, exact fit, continuation, locals, arguments and FORMTREE witness. |
| 658 NC3FULL | 16.58.31–16.58.35 | PASS. One byte of 89 appended with one byte free, no append on full record, subsequent Z and EOF. Both jobs compared full FB132 records on both DDs. |
| 659 NC1BOUND | 16.58.36–16.59.22 | PASS. 214 exports after registration, transfer to COMPILE removed, 16384 root words, 64 clearance, guard intact. |

Load-specific hex addresses were G!1 000A5CBC, G!3 000A59CC, G!112
000B90C0, SYN G!150 FORMTREE 000A7B7C, BCPLMAIN G!310 DEBUGINT 000BE648
and G!390 000AFA5C. Preserve the existing assignments. The caller and
output checks establish procedure behavior without defining a BCPL result.

## Private status follow-up

[NC3STATD](../../../tools/checks/run-ncc3-status) repeats the full case
with a job-private BCPLIO trace. The maintained runtime is unchanged.
At IODRET capture R15, IOSTATUS and IOPOS before register restoration.
At IOFIN append eleven triples as one binary FB132 record following Z.
VCHK compares that record and all original bytes and EOF. Predict zero
return and status through exact fit, then 12 for both truncated and full
appends, with position capped at 132. These private values await target
verification. Four isolated tests and simulated rendering passed. No
arguments prepares offline. Only --run submits.

## NC3STATD PASS — Batch D target verification complete

Operator reported 15 tests and preflight passing at
3e37a86c573f2be81263421f746419cb9369358c. JOB 660 ran 17.51.28–17.51.32
on 23 December 2026. All 15 steps returned zero, including VCHK, with
zero statements flagged and highest assembler severity zero. Panel RC0.
Retained evidence in `workarea/ncc3-status-9s5lxd75/NC3STATD`.

The operator's VCHK pass confirms the eleven fullword triples below
through the expected binary FB132 comparison and EOF. Values are decoded
from the checked oracle. The console did not print a raw trace.

| Calls | Case | IODRET R15 | IOSTATUS | Primary IOPOS after append |
| --- | --- | ---: | ---: | --- |
| 1–7 | Signed formatting | 0 | 0 | 3, 6, 10, 22, 26, 31, 44 |
| 8 | BCPALT selected | 0 | 0 | 4 |
| 9 | Exact fit | 0 | 0 | 132 |
| 10 | One byte free | 12 | 12 | 132 |
| 11 | Full buffer | 12 | 12 | 132 |

The last call followed the partial append. No independent reset of
IOSTATUS between them is claimed. The private status does not specify a
BCPL function result. JOBs 657–658 established uninstrumented behavior.
No production changes. [Registration proposal](ncc3-registry-20261223.md)
follows separately.

## Revision notes

- 2026-12-23 — ChatGPT Codex (GPT-6) recorded JOBs 657–659 and prepared the private status check.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded JOB 660 and Batch D target completion.
