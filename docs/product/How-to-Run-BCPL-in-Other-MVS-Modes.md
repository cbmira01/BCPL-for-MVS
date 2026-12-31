# How to Run BCPL in Other MVS Modes

*Cambridge BCPL Programming System for MVS 3.8J*

**Prepared by** — Claude Code (Claude Sonnet 5.5), 31 December 2026; owner direction recorded in the [EM.3 record](../../packaging/milestones/execution-modes/em3-decisions-20261231.md). Source of every statement: the Execution Modes tests, [EM.1](../../packaging/milestones/execution-modes/em1-results-20261231.md) and [EM.2](../../packaging/milestones/execution-modes/em2-results-20261231.md), run by the owner on a TK5 bench with a BCPL program linked with the production `BOOT_OBJ`. Nothing here has been checked on another MVS system. Where a step was not run, it says so.

For native application programmers who already build and run BCPL programs as batch job steps ([How to Compile and Run BCPL Programs](How-to-Compile-and-Run-BCPL-Programs.md)). This page covers the other ways to start a program: from TSO in a batch job, from a 3270 terminal, from an assembler program, and as a started task. Terms are explained in the [Explanation of the Cambridge Runtime and Libraries](Explanation-of-the-Cambridge-Runtime-and-Libraries.md).

## 1. Know before you go

| Finding | What it means for you |
| --- | --- |
| **No stack check unless you ask for it.** The default compiler option record `/N` plants no check. Option C (`/CN`) does. | Compile with `/CN` while developing, in every mode. Without it, deep recursion runs off the 64 KiB stack and ends in S0C4 or silent corruption; a production batch step then may end RC 0. Regression case 52 shows the option record. |
| **`[` and `]` in string literals become X'42' and X'43'.** | On a 3270 they show as `â` and `ä`. Avoid brackets in strings. This is the compiler's character table, not a terminal fault. |
| **Each start is fresh.** Statics and unfreed `GETVEC` blocks do not survive from one `CALL` or `LINK` to the next. | Nothing to clean up, nothing to carry over. |
| **No `TIME` (G!28) in the installed runtime.** | Use the BCPLTIME extension ([How to Use System Extensions](How-to-Use-System-Extensions.md)). |
| **No wait, no operator-command handling, no attention exit.** | A "long-running" program is a loop that computes; see section 5. |
| **Output reaches the terminal only at a newline.** | End every prompt with a newline. |

## 2. Run a program under TSO in a batch job

1. Link the program into a load library (`BOOT_OBJ` as for any native application).
2. Run `IKJEFT01` and give it `CALL` commands:

```text
//TSOB     EXEC PGM=IKJEFT01,DYNAMNBR=20,REGION=2048K
//SYSTSPRT DD SYSOUT=*
//SYSPRINT DD SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)
//SYSUDUMP DD SYSOUT=*
//BCPIN    DD *
a line of input
/*
//SYSTSIN  DD *
 CALL 'YOUR.LOAD.LIBRARY(YOURPROG)' 'parameter text'
/*
```

3. The commands run in order. **An abend in a called program ends the remaining commands** (a `TIME` after it printed nothing, and the abend wrote a dump). `STOP(n)` from BCPL does not. The parameter may be up to 100 characters and keeps its case in batch.

## 3. Run a program from a 3270

1. Log on to TSO. Give the program its terminal files once per session. Do not allocate record length, format or block size on `ALLOC` itself (it is refused); use `ATTRIB` and `USING`:

```text
FREE F(SYSPRINT BCPIN)
ATTRIB A80 RECFM(F B) LRECL(80) BLKSIZE(80)
ATTRIB A78 RECFM(F B) LRECL(78) BLKSIZE(78)
ALLOC F(SYSPRINT) DA(*) USING(A78)
ALLOC F(BCPIN) DA(*) USING(A80)
```

2. Start it with `CALL 'YOUR.LOAD.LIBRARY(YOURPROG)' 'parameter text'`.
3. The model program is [regression case 201](../../tests/bootstrap/201-conversation-loop/source.bcpl), `CONVERSE`. It prompts `YOU?`, reads a line, and answers with the line in upper case, its length, its word count and the text reversed. An empty line ends it. The same load module also runs as a batch step, which is how it is tested.

What you will see:

| Subject | Behaviour |
| --- | --- |
| Line width | `SYSPRINT` with LRECL 132 wraps at the 80-column screen. LRECL 78 is clean. |
| `BCPIN` record length | Always `USING(A80)`: the runtime's input buffer is 80 bytes, and a longer terminal record would overwrite the storage after it. |
| Typed text | Folded to upper case. A program that cares must not rely on lower case. |
| Prompts | Shown at once if they end in a newline; hidden until the next output otherwise. |
| End of input | `/*` is seen as end of data. An empty Enter reaches the program. |
| Long output | When the screen fills TSO shows `***`; Enter continues, PA1 returns to `READY`. |
| Abends | TSO shows `ENDED DUE TO ERROR+`; `?` gives the code. The session survives and the next `CALL` works. `STOP(n)` return codes are not displayed. |
| Running by name | Typing the program name instead of `CALL` needs the load library in a system library or the logon procedure. `ALLOC F(STEPLIB)` is refused here (`FILENAME RESTRICTED`). Not tested further. |

## 4. Stop a program that will not stop

A program that **computes without writing output cannot be interrupted from the terminal**. PA1 worked at a `***` pause but not during silent computing, and `TERMINAL SECONDS(10)` is refused on this terminal type. In one run the terminal stayed on the X clock for 17 minutes after attention attempts; the reason is not established. Plan for it: write output often in any program a person will wait for.

To end the session, from the operator console (on the TK5 bench: `tools/mvs/mvs-console --allow-disruptive mvs 'C U=HERC02'`, which asks you to confirm):

1. `D A,L` shows the user and its status.
2. `C U=HERC02` cancels that TSO user (system code S222, the session ends). Log on again.

## 5. Call a BCPL program from an assembler program

`LINK EP=` and `ATTACH EP=` both work with a BCPL program as the target (tested with five `LINK`s and several `ATTACH`es, one task at a time and two at once).

1. `LINK` returns the program's return code in register 15 (`STOP(100)` arrives as 100). Registers 6 to 9 are intact on return. An empty parameter is accepted.
2. `ATTACH` with `ECB=`: the return code is in the ECB after the subtask ends (`40000064` for `STOP(100)`). A subtask that abends (S0C9 was tried) does not abend the parent, which can attach another task.
3. `DETACH` takes **the address of a fullword that holds the TCB address**, not the TCB address itself. Giving it the TCB address ends the caller with S23E.
4. Give each concurrent task its **own output DD** (BCPL: `FINDOUTPUT("OUT1")`). Two tasks sharing `SYSPRINT` lost output once, in a run where the caller also failed. That is not shown to be normal, and not shown to be safe.
5. Two copies of the same BCPL module can run side by side.

Not tested: a recovery routine (`ESTAE`) in the caller.

## 6. Run a long-lived program as a started task

A started task is an ordinary program started by the operator command `START` from a procedure in a system procedure library. "Long-running" here means a program that keeps running between commands; it is not a different kind of program.

1. Add one **new** procedure member to a procedure library JES2 reads (on TK5, `SYS2.PROCLIB` worked). Never replace an existing member. Example:

```text
//YOURSTC  PROC BEATS=300
//STEP1    EXEC PGM=YOURPROG,TIME=1440,
//             PARM='&BEATS'
//STEPLIB  DD DSN=YOUR.LOAD.LIBRARY,DISP=SHR
//SYSPRINT DD SYSOUT=A,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)
//CONTROL  DD DSN=YOUR.CONTROL.DATA,DISP=SHR
```

2. `S YOURSTC` starts it. `D A,L` lists it. Its `SYSPRINT` goes to the JES2 printer under the banner `STC nnn`, not under a job number, so the job-report tools for batch jobs do not find it.
3. **Do not use `P` (STOP) or `F` (MODIFY).** The runtime has no routine that reads operator commands. `P` produced no message and no effect, and left the next `F` rejected with `IEE342I MODIFY REJECTED-TASK BUSY`.
4. To stop it politely, make the program poll a control data set: after each beat, open a DD, read one record, close it, and end the loop on a record that starts with `S`. A batch job can write that record. [Regression case 202](../../tests/bootstrap/202-control-record-loop/source.bcpl) tests the reading side (open, read, close again and again; one record per beat; stop on `STOP`).
5. `C YOURSTC` cancels it at once: `IEE301I ... CANCEL COMMAND ACCEPTED`, `IEF450I ... ABEND S222`, `$HASP395 ... ENDED`. No `IEF404I` is written for a cancelled task.
6. The loop computes all the time, because the runtime has no wait. A production service needs a wait service that does not exist (see the [EM.3 decisions](../../packaging/milestones/execution-modes/em3-decisions-20261231.md)).

Remove the member when you have finished (it is your member, and nothing else in the library changes). The console asks you to confirm `S`, `P` and `C` on the TK5 bench.

## 7. Other cases, from the manuals only

Not tested here. The sources are the IBM OS/VS2 manuals (releases 3.7 and 3.8, on bitsavers): authorized programs (APF), virtual-equals-real regions, checkpoint and restart, system exits and transaction monitors. A BCPL program has no code for any of them. Treat anything about them as a starting point for your own test, not as an instruction.
