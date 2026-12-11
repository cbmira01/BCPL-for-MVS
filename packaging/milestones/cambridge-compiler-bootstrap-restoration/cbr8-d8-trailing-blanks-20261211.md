# CBR.8 decision D8: ICINT20 drops trailing blanks of character input

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-11; owner direction recorded below

**Status** — Owner-approved; source change prepared, not yet verified on the target. Not an acceptance or closure.

## Decision

On 2026-12-11 the owner approved restoring the historical default for generic character input in ICINT20: trailing EBCDIC blanks of a record are dropped, so `RDCH` supplies a newline after the last non-blank character. The owner chose "Trim by default, amend 2 oracles" on a decision card; the agent's reading found three oracles, not two (below). Allocation of `TRIMINPUT` (G!20, a historical `LIBHDR` slot) is not part of this decision. Nothing is installed or promoted.

## Why

Round A (jobs 3013 to 3019, [plan record](cbr8-round-a-plan-20261210.md)) showed that the restored compiler sources compile only when trailing blanks are dropped: continued string literals (`*` then newline) failed on FB80 records, and the master and the LEX word tables are the only affected sources. The historical runtime trims by default, and the native BCPLIO contract here does too. ICINT20 was the odd one out because CBR.3 deferred `TRIMINPUT`.

## Change

- `cambridge-compiler/asm/icintv20.asm`: in `GETREC`, after the record is loaded and `SDLEN` set to 80, generic input (`SDTYPE` 2, including member input) sets `SDLEN` to the length without trailing blanks. `READREC` and the `INTIN` image reader do not use this length and are unchanged.
- Three accepted CBR.2 oracles checked that `RDCH` returned the blank padding. The padding-check line was removed from each, and nothing else changed: `tests/cbr2/skiprec.bcpl` (`FOR I=2 TO 80 DO UNLESS RDCH()=32 DO STOP(5)`), `tests/cbr2/skipedge.bcpl` (the same loop, `STOP(3)`) and `tests/cbr2/membercheck.bcpl` (`FOR I=3 TO 80 DO UNLESS RDCH()=32 DO STOP(11)`). The earlier evidence for those cases (jobs recorded in the CBR.2 closure) stays as history; it describes the padded behavior.
- New regression `tests/cbr8/trimblank.bcpl` (`ICTRIM`, completion `RESULT=28`): internal blanks are kept (`A  B`), a blank record gives an immediate newline, trailing blanks give newline at the last non-blank, EOF follows.
- `tools/checks/run-icint20-unrddd --rebuild` rebuilds `SKIPREC`, `SKIPEDGE` from the amended sources and adds `ICTRIM`. The saved-deck mode still needs a deck built from the old source and would fail on the amended behavior, so use `--rebuild`.
- The round A runner now takes the trimming interpreter from the repository and derives the padded control arm by removing the trim block.

## Checked by the agent (offline)

`python3 -m unittest discover -s tools/checks`: 1007 tests pass, including a check that the control arm removes exactly the trim block and that the new records keep assembler columns. The new assembler source has not been assembled and nothing has run on MVS.

## Operator checks (drafts for the owner)

1. `tools/checks/run-icint20-unrddd --rebuild` (submits jobs): `ICSKIP`, `ICSKEDGE`, `ICTRIM` expected `RESULT=26`, `27`, `28`.
2. `tools/checks/run-cbr2-panel --member-only` (submits jobs): `MEMBERCH` unchanged apart from the removed padding check.
3. `tools/checks/run-icint20-panel --generated-only` and `tools/checks/run-icint20-findparm` (submit jobs): unchanged results expected.
4. Round A rerun: unchanged results expected.

## Qualifications

- `TRIMINPUT` (G!20) is not implemented; there is no way to turn trimming off for binary-like card data. Record that for any future allocation request.
- Reading a trimmed record with `READREC` after `RDCH` has consumed part of it still copies the full 80-byte buffer.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): created.
