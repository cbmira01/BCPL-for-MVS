# REL.2 — bench result and closure (qualified)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; the results are owner-reported output, the closure is a proposal for the owner

**Status** — REL.2 round A and round B **PASSED on the bench**, owner-reported 28 December 2026. REL.2 **CLOSED (qualified)** by the owner on 28 December 2026 20:12Z ("Close REL2 as qualified, and move on to REL3"); the six qualifications below stand and the obligations go to [REL.3](rel3-opening-and-path-20261228.md).

## Results (owner-reported, from the pasted script output)

| Round | Revision | Jobs | Result |
| --- | --- | --- | --- |
| A, fourth run | `main` 60b025d9 | RL2PRB 5701, RL2PRH 5702 | Load fidelity 418/418. Three tailored variants MATCH 418/418 with no token left (CNTL and DATA, 4- and 8-character names); the fourth (1-character names) had all 418 records equal and a job trailer counted into the last dump (fixed by an end marker afterwards, unrerun). `RELA` allocated and deleted. |
| B install | `main` 3715632c | RL2B1I 5703, RL2B2I 5704 | Every step RC 0. Tailored members equal the reference exactly: NCCRT 183/183, NCCAPP 418/418, NCCREB 490/490 (trial 1); NCCRT 183/183, NCCAPP 418/418 (trial 2); no `@HLQ@`, `@SITE@` or `HERC02` left. |
| B run, `RELA.BCPL.TRYA.*` | same | RL2B1A 5705, RL2B1B 5706, RL2B1C 5707 | NCCRT PASS (18 steps, `LIBCHK` RC 4 as expected), NCCAPP PASS (37 steps), NCCREB PASS (41 steps), by the accepted `judge-ncc5`. |
| B run, `RELAHLQ1.BCPL.TRYSITE1.*` (8 + 8 characters) | same | RL2B2A 5708, RL2B2B 5709 | NCCRT PASS, NCCAPP PASS. |
| B cleanup | same | RL2BDEL 5710 | RC 0, and **deletion confirmed** (owner-reported `grep` of `RL2BDEL/jes.report`): an `IEF285I ... DELETED` line for each of the 12 trial datasets, six per prefix, none kept. (`IEFBR14` ends RC 0 whether or not a delete worked, so the messages, not the RC, are the evidence; the script's stage 3 judge still only prints a line and does not check them.) |

Evidence the agent checked itself (offline unit runs, rehearsals with stubbed bench calls, manual reading) is in [the REL.2 record](rel2-opening-and-decisions-20261228.md); this table is what the owner reported from the target system. The evidence folders are in the owner's `workarea/` and not in Git.

## What the result shows, and what it does not

- TSO `EDIT` in batch is a working tailoring tool on MVS 3.8J, and the installed layout `<HLQ>.BCPL.<SITE>.*` runs the native compiler jobs under a prefix other than `HERC02`, with the shortest, a typical and the longest names the design allows.
- It does not show an install from tape (REL.3), a build on an untouched TK5 (REL.4), the Standard Library sample under a trial prefix, or the MR10 and boot job bodies under a trial prefix.

## Qualifications proposed for closure

1. The trials ran on the long-lived TK5, copying datasets from the working `HERC02` copies, not from tape and not on an untouched system.
2. Only the three native job bodies (`NCCRT`, `NCCAPP`, `NCCREB`; the last on the first trial only) were exercised under a trial prefix. The MR10 suite jobs and the six boot job bodies use the same substitution but have not been run; the Standard Library sample has no installed object decks before the REL.3 freeze.
3. The tailoring step is a procedure, not yet a shipped recipient job. The generators (`tape_jcl.py`, `render_bsl_sample.py`) are not yet wired into the freeze path.
4. The script's stage 3 does not itself check the `DELETED` messages (the owner checked them by hand); a refused `CHANGE` still ends the step RC 0, so every tailoring check must compare the member, as the scripts do.
5. The 1-character-name variant had a probe fault (trailer counted into the last dump) and was not rerun after the fix; its tailoring matched record for record. Trial names of 4 and 8 characters were run end to end.
6. Evidence is the owner's pasted output; the folders are not committed.

## Obligations passed to REL.3

Wire the generators into the freeze, package the `EDIT` tailoring as a recipient job and document it, build the Standard Library object decks and run the sample, run the MR10 and boot job bodies under a trial prefix, build the `0.2.0-rc1` tape on `BC0006`, and prove an install from that tape. Make the recipient quick start use the tailored copies.

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): created; results recorded; closure proposed, not recorded as decided.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the owner-reported confirmation that all 12 trial datasets were deleted.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure of REL.2 (qualified).
