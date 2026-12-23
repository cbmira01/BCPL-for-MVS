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
