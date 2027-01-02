# Native Coroutines NC.2: round A and round B results

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2027-01-01; owner direction: "Open NC2 as a repair. Will it have regression tests?" (owner, 19:10Z); both rounds run by the owner

**Status** — **Results recorded. Closure of NC.2 and the opening of NC.3 are the owner's decisions and are not recorded here.** Nothing is installed. `0.2.0-rc1` is unchanged.

Evidence classes: the job results and output below are **owner-reported**; the readings of causes are **agent analysis** and are marked as such.

## Round A (`main` f2096cc6, JOBs 5998 to 6002)

| Job | Result |
| --- | --- |
| NCOA | PASS, cases 177 to 183 |
| NCOB | cases 184 to 186 PASS; 187, 188, 189 abended S0C1 at PSW 00D3F4B6; the example printed all six lines then abended S0C1 at PSW 00000004 |
| NCOC | PASS, `BCPLQSAM` 163 and 164 |
| NCOD | PASS, run RC 16 |
| NCOP | ten links RC 4; the names were merged in one list |

Agent analysis: 00D3F4B6 is the unbound-global sentinel for G!301 (C7D3F004 + 4 × 301, 24 bits, minus the instruction length). Cases 187 to 189 call the test-only `CO4PROB` probe, which the bootstrap CO.4 batch merged into a private copy of `BCPLCO`; the bridge was not at fault. The example returned from `START` instead of calling `FINISH`.

## Round B (`main` a1b89a46, JOBs 6011 to 6016, build RC 0)

| Job | Step count | Result |
| --- | --- | --- |
| NCOA, JOB 6011 | 43 | PASS, 7 cases (177 to 183) |
| NCOB, JOB 6012 | 28 | PASS, cases 184 to 186 and the example (4 cases) |
| NCOC, JOB 6013 | 16 | PASS, `BCPLQSAM` 163 and 164 |
| NCOD, JOB 6014 | 12 | PASS, run step RC 16, no case lines |
| NCOE, JOB 6015 | 24 | PASS, cases 187 to 189 |
| NCOP, JOB 6016 | 33 | diagnostic, see below |

All assembler and compile steps RC 0; assembler statements flagged: 0 in every job.

**NCOP (diagnostic).** `CO2INIT`, `CHANGECO` and `CO3DROP` stay unresolved whichever runtime object is left out (NCCLIB, NCCAPT, NCCIO, NCCMAIN, NCCSEC, NCCLEV, NCCTEMPT, BCPLMEM, BCPLBYTE, BCPLRGS), and also when the program (RC 12, entry missing) or the selection table is left out. They disappear (0 unresolved, link RC 0) only when the EXTLIB include, and so `BCPLQSAM`, is left out. So the names are referenced from the `BCPLQSAM` object.

## What this settles

| Question | Answer |
| --- | --- |
| Q1 | Coroutines as shipped do not work (NC.1). With the bridge section they work. |
| Q3 | **All 13 accepted coroutine cases (177 to 189) pass on MVS against `CBRCOMP` objects with the expected output unchanged.** Cases 187 to 189 ran with the job-private `BCPLCO` copy that carries the test-only probe, as the bootstrap CO.4 batch did, not with the installed `BCPLCO`. The manual example passes. The duplicate-export negative ends RC 16. Only the direct path (`/C/`) was tried. |
| Q4 | `BCPLQSAM` cases 163 and 164 pass when `BOOT(BCPLCO)` is linked and `BOOT(BCPLREG)` is left out. Without `BOOT(BCPLCO)` the link has the three names unresolved, and the probe shows the reference arrives with the `BCPLQSAM` include. |

## Unexplained: where the reference in `BCPLQSAM` comes from

**Agent analysis, from the repository only.** The source `system-extensions/bcplqsam/bcplqsam.asm` contains no `EXTRN`, no V-constant and no text `CO2INIT`, `CHANGECO` or `CO3DROP`; the BCX macros, `BCPLRGS` and the core runtime have none either. The installed member is a direct IFOX assembly of the installed `EXT_ASM(BCPLQSAM)` (`bootstrap-toolchain/jcl/bcplqsam.jcl`, no link step). So the repository does not explain the reference. The possibilities I cannot separate offline: the installed `EXT_ASM` or `EXT_OBJ` member differs from the repository source; or the linkage editor reports the names for another reason inside the `BCPLQSAM` module. The round A link map placed the three unresolved names 12 bytes apart inside the module, just after `QSMEND`. **Recorded as unexplained.** The link rule does not depend on it: `BOOT(BCPLCO)` in the link makes `BCPLQSAM` work. A read-only way to settle it is to compare the installed `EXT_ASM(BCPLQSAM)` with the repository file.

## Limits found

- A program that uses coroutines must end with `FINISH`. Returning from `START` after `CO3INIT` faulted (S0C1 at address 4) in round A, after all output was printed. The example was changed to end with `FINISH`, and round B passed. Whether the fault is native-only was not tested.
- Cases 187 to 189 need the test-only probe; it is not part of the user workflow.

## Slip in round B's script

The prompt said "five jobs" and "NCOA to NCOD" while six jobs ran. It now says six jobs and NCOA to NCOE.

## What is not decided

Closing NC.2, opening NC.3 (documentation and milestone closure), and the fate of the unexplained `BCPLQSAM` reference are the owner's decisions.

Update 2027-01-02 (NCQ round B, JOB 6039): the three names belong to a linked `NCCOGLB` section that the probe job never assembled, present only when the one-card include dataset was in SYSLIN. A stale-data explanation is being tested; until it is settled, the statement that `BCPLCO` is needed in every `BCPLQSAM` link is unproven. See [the NCQ record](ncq-qsam-coroutines-20270101.md).

## Update, 2027-01-02 (NCQ round C)

The cause is found: the one-card `&&PUN` dataset of the NC.2 QSAM link was never written (`OBJECT,NODECK` puts `PUNCH` cards in `SYSGO`), so the linkage editor read stale content after it. `BCPLQSAM` needs no `BOOT(BCPLCO)` (JOB 6051, links P1, P3, P4). Cases 163 and 164 passed in round B because BCPLCO resolved the stray stubs. Round D (JOB 6070, 2027-01-02) ran those cases without BCPLCO and both passed. Details: [ncq-qsam-coroutines-20270101.md](ncq-qsam-coroutines-20270101.md). The text above is unchanged.

## Revision notes

- 2027-01-01 — Claude Code (Claude Sonnet 5.5): record written.

## Correction, 2027-01-01 (NCQ round A, JOB 6026, owner-reported)

The statement above that the three names "come in with the `BCPLQSAM` include" is **not supported**. In JOB 6026 the installed `EXT_OBJ(BCPLQSAM)` link-edited alone (`NCAL`, MAP, XREF) ends RC 0 with no unresolved names, as do fresh assemblies of the installed `EXT_ASM(BCPLQSAM)` and of the repository file. So the installed object does not reference `CO2INIT`, `CHANGECO` or `CO3DROP`, which agrees with the repository source. What the NCOP probe actually showed is that the names stay unresolved in that particular link until the `EXTLIB` include card is left out; the cause is still unknown and is the subject of job NCQC. The rule that `BOOT(BCPLCO)` goes into the link with `BCPLQSAM` stands as an observed fact (cases 163 and 164 passed), not as an explanation. Also from JOB 6026: the object assembled from installed `EXT_ASM` equals the object assembled from the repository text (IEBCOMPR RC 0), but both differ from the installed `EXT_OBJ(BCPLQSAM)` (RC 8, records not yet examined). The source text comparison printed 8224 records against 1083 because the report segment also held the listings of the next steps (agent slicing fault, fixed); it is to be repeated.

## Revision notes

- 2027-01-01 — Claude Code (Claude Sonnet 5.5): correction above; original text unchanged.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): update after NCQ round B.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): update after NCQ round C (cause found).
