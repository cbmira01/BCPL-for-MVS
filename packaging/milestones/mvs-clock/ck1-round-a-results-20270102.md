# MVS Clock: CK.1 round A results and the CK.2 round

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2027-01-02; owner direction: run CK.1 round A (owner ran it 2 January 2027 12:38Z); keep further rounds few

**Status** — CK.1 round A **run by the owner** (evidence below is owner-reported). Stage 1 worked. Stage 2 (the private measurement job) **did not produce readings**; the cause is understood by reading and is repaired offline. CK.2 is **prepared and not authorized**: it needs the owner's separate yes, and its pause stage a second one. Marches and rules remain as proposed in the [opening record](ck0-opening-20270102.md).

## Identification of the run (rule: a job number is never an identifier on its own)

| Item | Value |
| --- | --- |
| Source | `main` at 13865b4b (merge of PR 263) |
| Date and time | 2027-01-02 12:38Z to 12:40Z (host `date -u`; owner's `date` read 07:38 EST) |
| Test | `tools/checks/run-ck1-round-a`, stages 1 and 2 |
| Job | CK1A (JOB 6084, 2 January 2027 12:39Z, an extra) |
| Evidence on the bench | `workarea/ck1-round-a-20270102T123829Z/`, `workarea/ck1-trial-p3_bej_2/` |

## What the owner's output shows (owner-reported)

| # | Finding | Source in the output | Class |
| --- | --- | --- | --- |
| 1 | The Hercules build is **4.9.1.0-SDL** (SDL 4.x Hyperion, build date 8 December 2025), so the source reading in the [time-base overview](ck0-hercules-time-base-20270102.md) is of the right family. | `hercules version` | Observed |
| 2 | `tk5.cnf` line 22 is **`TZOFFSET +0000`**; `TIMERINT` is set to 10000 (`tk5_updates/01`); `TODDRAG` is 1.000000. No `YROFFSET` or `SYSEPOCH` line appears in the searched files. | `tk5.cnf`, clock-line search, `toddrag`, `timerint` | Observed |
| 3 | The guest TOD **equals host UTC**. `clocks` at 12:38:35 shows `tod = h/w`, **off = 0**, and a TOD time of 12:38:35.372938 while the host `date -u` read 12:38:33 two seconds earlier. | `clocks`, `container-clock.txt` | Observed |
| 4 | **MVS itself shows local time one hour ahead of UTC.** `D T` at 12:38:38: `LOCAL: TIME=13.38.38 ... UTC: TIME=12.38.38`. The same message appears at IPL on 2026.353 (`LOCAL 12.39.39`, `UTC 11.39.39`). So the hour is an MVS time-zone setting, **not** Hercules `TZOFFSET`. | `D T`, log lines 370 and 371 | Observed |
| 5 | The container is **UTC** (no `/etc/localtime`, `TZ` empty); the WSL host is America/New_York. The Hercules log stamp is therefore UTC. | `host-clock`, `container-clock` | Observed |
| 6 | `ipl.rc` only answers `IEA101A`, `IEA305A` and `HHC00010A` through helper scripts and ends with `/d t`. It contains **no clock setting**. `/tk5/local_conf/tk5.parm` does not exist. | `ipl.rc`, `tk5.parm` | Observed |
| 7 | Log lines with two stamps: 31,055 (stage 1) and 31,129 (after the job): `+1:00:00` 24,109, `+0:59:59` 6,945, and **one** line at `+0:49:46`. **Caution:** the reader required a two-digit hour in the MVS stamp, but MVS prints the hour with a blank below ten (`/ 0.57.02`), so the night lines were left out of those counts. The reader is corrected (this PR); the counts are to be redone. | `log-two-stamps` | Observed, **count superseded** |
| 8 | Job CK1A: compile `CBRCOMP` RC 0, selection assembly `IFOX00` RC 0, **link `LCK` RC 4**; the run step was bypassed; no readings. | job summary | Observed |

## Readings against the proposals

| Q | Status | Evidence and what is open |
| --- | --- | --- |
| Q1 boot | **Answered for Hercules, open for MVS.** At IPL the guest TOD is host UTC with offset 0. Nothing in `ipl.rc` sets the clock, and `clocks` shows offset 0 now, so no `SCK` has shifted it. | Findings 2, 3, 6. |
| Q2 time base | **Partly answered.** The base is host UTC with no offset. The "+1 hour" is not Hercules: it is MVS's own local-time zone. **My earlier expectation (a `TZOFFSET +0100`) was wrong** and is corrected in the overview. Where MVS keeps the zone (PARMLIB, a reply to `IEA101A`, a module) is open. | Findings 3, 4. |
| Q3 advance, Q4 accuracy | **Not answered.** One instant only; CK.2. | — |
| Q5 two clocks | **Answered in outline.** First stamp: container UTC at log write. Second: MVS console time, local time (UTC plus one hour). One-second differences are the write delay. The `+0:49:46` line is **open**; the reader now has `--outliers` to place it. | Findings 5, 7. |
| Q6 records | **Open.** In this winter sample MVS job and console times are UTC+1, so job stamps after 23:00Z carry the next date. Whether the offset changes in summer is not established (only winter logs exist; nothing tracked applies daylight time). Not yet written as a rule. | Findings 4, 5. |

## Why CK1A failed to link (agent reading; the JES report was not read)

The selection step runs with `OBJECT,NODECK` and the link read `SYSPUNCH` (`&&PUN`). That option writes no `SYSPUNCH`; the `INCLUDE` card for `BCPLTIME` travels in `SYSGO`. The job linked a never-written temporary dataset, left the `BCPLTIME` dispatcher unresolved and ended RC 4. This is the same fault found in the NC.3 follow-up ([NCQ record](../native-coroutines/ncq-qsam-coroutines-20270101.md); `run-nco-build` carries the fix). I copied the older NC.1 job builder. **Status: inference** from a known cause, **not confirmed by the report.** The round's CK2 run prints the `IEW` and `IEF` lines of any failing job and keeps them in `diagnostics.txt`, so a different cause will show.

**Repair, offline:** `SYSPUNCH DD DUMMY`, link `&&OCK` and `&&OSEL` only, a lint rule that refuses a deck reading `&&PUN`, a test for it, and the link warning (RC 4) is no longer a pass.

## CK.2 round A (prepared, not authorized)

`tools/checks/run-ck2-round-a`, run from `main` after this record is merged (`CK2_MINUTES=30 CK2_INTERVAL=60` by default):

1. **Stage 1 (Y):** the repaired CK1A (six raw `STCK` and `TIME DEC` readings), and **CK2P**, a read-only `IEBPTPCH` listing of every member of `SYS1.PARMLIB` searched for time-zone words, plus a copy of the scripts that answer `IEA101A` (`SCR101A_default`, `tk5.rc`, `tk5_updates/*`). Answers where MVS keeps its zone.
2. **Stage 2 (Y):** about 30 paired samples, one a minute: `clocks` and `D T`, each bracketed by host `date -u`. Display commands only; no job. Answers Q3 and Q4 to about a second over half an hour.
3. **Stage 3 (separate Y, default skip):** `docker pause` for 30 seconds, then `docker unpause`, with a sample before and three after. **Disruptive for the emulator**; guarded by the JES idle check. Answers what the guest clock does after a pause.

Nothing is installed or changed; CK1A and CK2P use job-private datasets and read `SYS1.PARMLIB` with `DISP=SHR`. Rehearsed end to end with stubbed docker, console and JES tools (real gates, argument parsing, runner chain, `collect`/classify). Not verified: that `CBRCOMP` compiles `ckclock.bcpl`, that the link now passes, the packed `TIME DEC` layout, and that `IEBPTPCH` prints `SYS1.PARMLIB` in the size SYSOUT allows.

## Decisions for the owner

1. **Authorize CK.2 round A**, stages 1 and 2 (recommend yes) and stage 3 (your call; it pauses the emulator for 30 s).
2. Whether the one-hour MVS zone is to be treated as fixed or as a setting to document only (no change is proposed; rule K1).

## Owner approval

- 2 January 2027 12:38Z: ran CK.1 round A (stages 1 and 2, both Y). Nothing else authorized.

## Revision notes

- 2027-01-02 — Claude Code (Claude Sonnet 5.5): record written.
