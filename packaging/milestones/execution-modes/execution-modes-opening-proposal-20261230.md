# Execution Modes milestone — opening proposal

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; owner direction: test BCPL under the modes of MVS execution, most curious about TSO from a 3270 session, keep one model program only (30 December 2026 18:27Z)

**Status** — **OPEN**, 30 December 2026 22:14Z (owner chose "Open both" on the decision card). Rules E1 to E6, marches EM.0 to EM.3 and decisions 1, 2, 5 and 6 are approved as recommended. **Exceptions:** each bench round (EM.1 onward) needs the owner's separate yes, so does adding a started-task procedure to MVS (decision 4), and whether the owner can log on to TSO (decision 3) is unanswered. Nothing here has run on MVS or Docker. Source read at `main` 4ee3012. MVS facts are marked **[manual]** (IBM manuals on bitsavers, OS/VS2 releases 3.7 and 3.8) or **[unverified]** (needs the bench). **Later: CLOSED (qualified)** by the owner's merge of the EM.3 closure change, 31 December 2026; see the [EM.3 record](em3-decisions-20261231.md).

## Goal

For each execution mode, a tested answer (WORKS, WORKS WITH LIMITS, DOES NOT WORK) with the reason, and a how-to page for the modes that work. Centre: BCPL under TSO from a 3270 terminal. Building new runtime services is a separate choice, made after the tests.

## The modes

| # | Mode | Depth proposed |
| --- | --- | --- |
| 1 | Batch job step (`EXEC PGM=`) | Baseline, already tested at length. No new tests. |
| 2 | TSO foreground, `CALL` from a 3270 session, and as a command (program found through the command search) | **Centre.** Full probe set (T1 to T9). |
| 3 | TSO in batch: `IKJEFT01` in a job, `SYSTSIN` commands including `CALL` | Short. One job; cheap, and it shows which TSO-service assumptions are terminal-specific. |
| 4 | Started task: operator `START` of a procedure in the system PROCLIB | Short. One procedure, one `START`, one `STOP`. Needs a PROCLIB member: owner decision. |
| 5 | Long-running: waits for work, answers `STOP` and `MODIFY` | Test only what the runtime can do today (a timed wait loop). Genuine operator-command handling needs new services: choice after the tests. |
| 6 | Called by another program (`LINK`, `ATTACH`) | One assembler caller linking a BCPL program, one attaching two. |
| 7 | Special cases: APF-authorized, V=R, checkpoint/restart, system exits, transaction monitors | Written up from the manuals only, no tests. |

Other ways to start a program exist (a `LOGON` procedure that runs it directly, a started task with `TIME=1440`, a subsystem), but they are variants of 2, 4 and 5 and are only mentioned.

## What I found in the repository

- No record of BCPL running under TSO, in any mode: a search of the tracked tree for TSO, `IKJEFT01`, `TPUT`, `TGET`, `STAX` and 3270 use finds only the MVS briefings and a passing mention of TSO `EDIT`/`SUBMIT` in a release walkthrough. **Not exhaustive.**
- The runtime, from `core-runtime/asm/`:
  - Start-up (`bcplmain.asm`) builds its own save area, decodes the EXEC PARM from R1, takes one `GETMAIN EC` block for global vector and stack, and ends through `S.FIN`.
  - All stream I/O is QSAM on fixed DD names: `SYSPRINT` (put), `BCPIN` and `BCPINB` (get, with end-of-data exits), `BCPALT`, plus dynamic lookup of DDs through `RDJFCB`. The DCBs code no `RECFM`, `LRECL` or `BLKSIZE`; they come from the DD.
  - There is **no** `STAE`, `ESTAE`, `SPIE`, `STIMER`, `WAIT` or `POST` anywhere in the assembler sources (grep). So a program abend is left to the system, an attention interrupt is not handled by the runtime, and there is no way to wait without computing.
  - Failures are reported with `WTO` (for example `BCPLMB LOOKUP FAILED DDNAME`), which reaches the operator console, not the terminal.

## TSO facts, with their source

| Fact | Status |
| --- | --- |
| `CALL 'dsn(member)' 'parm'` loads and runs a load module from a PDS, passes up to 100 characters of parameter, and R1 points to a fullword that addresses a halfword count followed by the text. | [manual] TSO Command Language Reference, CALL |
| `ALLOCATE FILE(SYSIN) DA(*)` and `FILE(SYSPRINT) DA(*)` connect a DD to the terminal. | [manual] same, ALLOCATE examples |
| `IKJEFT01` in a batch job reads commands from `SYSTSIN`, writes to `SYSTSPRT`, and creates a TSO environment; in batch, `GETLINE` reads `SYSIN` and `PUTLINE` writes `SYSPRINT`. | [manual] TSO Programming Library (Release 3.7), TMP in the background. Exact DD names for `IKJEFT01` in 3.8 **[unverified]** |
| The ATTN key interrupts a running program; the owner may press ENTER to resume. A program only sees it if it has an attention exit. | [manual] Terminal User's Guide; exit mechanics (`STAX`) **[unverified]** |
| The terminal DD has no record format of its own, so `ALLOCATE` may need `RECFM`/`LRECL`, or the runtime's `OPEN` fails. | **[unverified]** |
| The program runs as a subtask of the terminal monitor; its region is the LOGON region; `GETMAIN` over that fails. | **[unverified]**, the manual states TMP runs programs by `ATTACH` |
| The runtime's PARM decoder accepts the `CALL` form (no high-order bit on the last address word). | **[unverified]**, needs a read of `bcplmain.asm` start-up and a probe |

## Probe set, TSO foreground (T1 to T9)

All use one tiny test member and a short terminal session. The owner needs a 3270 (the bench exposes port 3270) and a TSO user; which user and logon procedure the bench has is **[unverified]**.

| ID | Probe | Learns |
| --- | --- | --- |
| T1 | `CALL` an existing batch-tested native program (hello, with PARM) with `SYSPRINT` to `DA(*)` | Does start-up work, does PARM arrive, does output reach the screen |
| T2 | Same with `SYSPRINT` to a dataset | Isolates the terminal DD from TSO itself |
| T3 | Read a line from the terminal through `BCPIN` allocated to `DA(*)`, echo it | Terminal input through QSAM |
| T4 | Prompt, read, loop until an empty line | A real line-by-line dialogue, and whether output appears before the read |
| T5 | Output of 100 and 1,000 lines | Truncation, line length, screen paging and the "more" behavior |
| T6 | Deliberate abend (S0C7) and a bad `GETVEC` | What the user sees, and whether the session survives |
| T7 | Run a program that never ends, press ATTN | What happens without an attention exit |
| T8 | Run as a TSO command: link the member into a library on the command search, type its name | Whether it starts without `CALL` |
| T9 | Two `CALL`s in a row in one session | Whether the runtime leaves anything behind (static state, DCBs, storage) |

Expected answers are written before the session, each as a short line to compare with what the screen shows. The session script is a numbered list the owner follows, with the exact commands to type, so a session lasts a few minutes. Terminal output is pasted back, with the screen as text.

## After the tests: the choice

If T3 to T5 show that line input and output work, the model program is a small interactive example and no runtime change is needed. If they fail, the options are:

- **A. Document the limit** and the working subset (output to the terminal only, input from a dataset). No code.
- **B. Line services:** a small runtime service pair (`TGET`/`TPUT` or `GTSIZE`-aware line I/O) and an attention exit. This allocates global numbers and perhaps an X-class instruction, so it needs the registries and owner approval.
- **C. Full-screen terminal services.** Large; needs a full-screen interface on the TK5 system that has not been looked at. Not recommended before B has been in use.

## The one model program

My reading, for the owner to correct: **one** example is kept in the tracked repository, built with the milestone's tooling and mentioned in the how-to page, and every other probe lives untracked in `workarea/execution-modes/`, written by the agent and delivered by a bench script as in the Owner Review proposal, with copies in the project's shared folder. The model program is chosen after the tests; the likely candidate is a prompt-and-reply loop.

## Rules (proposed)

| ID | Rule |
| --- | --- |
| E1 | Test first, build later. No runtime or registry change before the owner has chosen A, B or C. |
| E2 | Probes never replace or promote accepted objects, and use job-private or candidate namespaces. |
| E3 | Each bench round is one script and one reply; interactive sessions are scripted lists, the owner reports the screen text. |
| E4 | No console `START` or PROCLIB edit without the owner's separate Y; the PROCLIB member is a new member in a candidate library, never an IBM-supplied one. |
| E5 | Results use WORKS, WORKS WITH LIMITS, DOES NOT WORK, BLOCKED or NOT RUN, and say who observed them. Manual facts are cited, not presented as tests. |
| E6 | Pre-flight: confirm the bench has TSO enabled, a usable user and a terminal path. If not, mode 2 is BLOCKED and the owner decides. |

## Marches (proposed)

| March | Content |
| --- | --- |
| EM.0 | Read the runtime start-up, abend and DD handling in full, write the probe programs and the T1 to T9 session script, and verify TK5 TSO facts. No bench. Owner confirms the bench has TSO. |
| EM.1 | One bench round, modes 2 and 3 (T1 to T9 and the `IKJEFT01` job). |
| EM.2 | Modes 4 to 6 (started task, long-running loop, `LINK`/`ATTACH`). |
| EM.3 | Owner chooses A, B or C; model program; how-to page, modes 7 written up. |

## Decisions for the owner

1. Open the milestone with rules E1 to E6 and marches EM.0 to EM.3. **Recommend yes**, after Owner Review is open. EM.0 (offline) may run alongside Owner Review; bench rounds (EM.1 onward) wait until you are ready for them.
2. Depth for modes 3 to 6 as in the table (short tests). **Recommend yes.** Mode 7 is documentation only.
3. Is TSO enabled on your bench, with a user you can log on as? If not, EM.0 must find that out first. **Recommend** you check with a 3270 login before EM.1.
4. Permission, when EM.2 comes, to add a candidate PROCLIB member for the started task. **Recommend** ask then, not now.
5. The model-program reading above (one tracked example). **Recommend yes.**
6. After tests, build line services (B) only if T3 to T5 fail. **Recommend** decide then.

## Owner approval

The owner approved opening the milestone (30 December 2026 22:14Z). Approval covers the plan and offline work (EM.0) only. Still needed: the owner's yes for each bench round, for any PROCLIB member, and the answer on TSO logon.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): proposal written.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): order with Owner Review stated.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded the owner's opening approval and its exceptions.
- 2026-12-31 — Claude Code (Claude Sonnet 5.5): recorded the milestone's closure on the owner's merge of the EM.3 closure change.
