# Owner Review milestone — opening proposal

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; owner direction: personal review of the project, repository, documents and trial programs of various sizes (30 December 2026 18:21Z); programs and JCL written by the agent and kept untracked (18:27Z)

**Status** — **OPEN**, 30 December 2026 22:14Z (owner chose "Open both" on the decision card). The plan, Rules 1 to 6 and decisions 1 to 5 are approved as recommended. Nothing here has run on MVS or Docker. Source read at `main` 4ee3012.

## Goal

The owner has read the repository and the documents, has used the released system on programs of several sizes, and can say for each finding whether to fix it now, later or leave it. The milestone produces one findings list and fixes from it. It adds no capability.

## Marches

| March | Work | Owner effort |
| --- | --- | --- |
| OR.1 Read the repository | A guided route through the top-level areas (below). The agent supplies a one-page map per area: what it is for, what is evidence, what is generated, what is history. | Reading |
| OR.2 Read the documents | The product manuals in Diataxis order, then the project guides, then the MVS briefings. | Reading |
| OR.3 Run programs | The agent writes the programs and JCL, the owner compiles and runs them from the released guide's instructions, as far as the guide allows. | Bench |
| OR.4 Sort the findings | Every finding becomes FIX NOW, LATER or LEAVE. Fixes go in batches, one PR each. | Decision |

The owner reports findings in chat. The agent keeps them as one numbered list, `findings.md`, in the project's shared folder (`/mnt/project-files/owner-review/`), outside the bench's `workarea/`. At OR.4 the agent copies the sorted list into a tracked closure record.

## OR.1 Guided route through the repository

About 4,000 files; the route below reads roughly twenty of them in full and skims the rest.

1. [README.md](../../../README.md), [AGENTS.md](../../../AGENTS.md), [packaging/milestones/README.md](../README.md): what the project claims and how it is governed.
2. The three environments: `mr10-kit-compiler/`, `bootstrap-toolchain/`, `native-cambridge-compiler/`, with `cambridge-compiler/` as the historical source.
3. Runtime and libraries: `core-runtime/`, `system-extensions/`, `bcpl-standard-library/` (`modules.yaml` first), `standard-library/`.
4. Machinery: `tools/`, `tests/`, `config/dspal.yaml`, `docker/`.
5. Records: `packaging/` (architecture, operations, distribution, evidence), read only through the indexes; `packaging/archive/` is history.
6. Evidence kept as found: `richards-bcpltape/`.

## OR.2 Documents

Tutorial on BCPL Programming, then How-to Compile and Run, Reference for the BCPL Language, Reference for the Standard Library, Explanation of the Runtime and Libraries (all under `docs/product/`); then `docs/project/` and the MVS briefings in `docs/`. The owner notes gaps, errors and anything that reads as written for the agent rather than a user.

## OR.3 Trial programs

The agent has no compiler or MVS here, so the programs are written and read against the language reference only; the first compile is on the owner's bench, and compile errors are findings. Each program has an expected output computed independently of the BCPL (by hand or a short Python model) so a wrong answer is visible.

| ID | Size | Program | What it exercises |
| --- | --- | --- | --- |
| S1 | small | Word and line count of an input file | `SELECTINPUT`, `RDCH`, end of file, `WRITEF` |
| S2 | small | Prime sieve to N from PARM | PARM stream, vectors, `GETVEC`/`FREEVEC` |
| S3 | small | Number base conversion table | BSLCVT, formatted output |
| S4 | small | Recursion: Towers of Hanoi and Ackermann | stack depth and the stack check |
| M1 | medium | Report from sorted fixed-record input: read, sort, subtotal, print | BCPLQSAM, BSLSORT, BSLSTR, BSLCVT |
| M2 | medium | Word frequency table | BSLCOLL, BSLSTR, BSLSORT |
| M3 | medium | Matrix routines and a linear solve | BSLARR, BSLMATH |
| M4 | medium | Producer and consumer with coroutines | coroutine extension |
| L1 | large | Expression interpreter: scanner, parser, evaluator, in four separately compiled sections | sections, `GET` headers, BCPLSTB table, link-edit |
| L2 | large | Text formatter (fill, justify, paginate) over a PDS member | QSAM in and out, many sections, long run |
| L3 | large | Menu-driven record maintenance with an in-memory index | collections, sorting, files, error paths |

Sizes: small a page or less; medium 150 to 400 lines in one or two sections; large 600 or more lines in three or more sections. Each program ships with a job deck for the native compiler and one for the MR10 kit compiler where it applies (L1 and L2 only on the native compiler).

### Where the programs live

They stay untracked. The agent cannot write to the bench, so the route is: the agent produces one bench script (no shell fail-fast, per the operator policy) that writes the sources, decks and expected outputs into `workarea/owner-review/` with heredocs, and refuses to overwrite files the owner has edited. The script is re-runnable. A copy of every program source and the script is kept in `/mnt/project-files/owner-review/`, because `workarea/` is untracked and a clean rebuild or `tools/clean-workarea` deletes everything in it; the bench copy can always be regenerated from the shared copy. The findings list is in the shared folder too (see the Marches section).

## Rules (approved)

| ID | Rule |
| --- | --- |
| Rule 1 | No change to accepted baselines, no promotion, no installs, no tape. Nothing in the review is a release step. |
| Rule 2 | Programs and decks are untracked: on the bench only in `workarea/`, with copies in the project's shared folder. Only the one model program of the Execution Modes milestone and the OR.4 closure record are committed. |
| Rule 3 | Each bench batch is one script and one reply; the owner pastes output once per batch. |
| Rule 4 | The findings list is kept by the agent in the project's shared folder (`/mnt/project-files/owner-review/findings.md`); no bench file lives outside `workarea/`. |
| Rule 5 | Fixes are batched: one PR per batch, each finding cited by number, regression added where a contract was repaired. |
| Rule 6 | The agent does not triage for the owner: OR.4 shows each finding with a recommendation and the owner decides. |

## Acceptance (proposed)

- OR.1 and OR.2 are recorded as done by the owner, with the findings noted.
- The owner has compiled and run at least one program of each size and recorded what happened.
- Every finding is sorted FIX NOW, LATER or LEAVE; FIX NOW items are merged or explicitly deferred.
- The closure record lists findings, dispositions and anything not reviewed.

## Decisions for the owner

1. Open the milestone with Rules 1 to 6. **Recommend yes.**
2. Program list: accept as is, or strike or add. **Recommend accept**; L3 is the first to drop.
3. Native compiler first for every program, MR10 kit variants only for S1 to S4 and M1. **Recommend yes.**
4. Findings reported in chat and kept by the agent as `findings.md` in the shared folder (Rule 4), with program sources copied there too. **Recommend yes.**
5. Order: Owner Review opens first; Execution Modes marches that need no bench (EM.0, offline) may run alongside it, and bench rounds for Execution Modes wait until you are ready for them. **Recommend yes**; OR.3 doubles as the guide's first hands-on trial.

## Owner approval

The owner approved opening the milestone, Rules 1 to 6 and decisions 1 to 5 as recommended (30 December 2026 22:14Z). Approval covers the plan and offline work only; each bench batch is still run by the owner.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): proposal written.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): findings list moved to the shared folder, rules renamed Rules 1 to 6, order stated.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded the owner's opening approval.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): marches renamed OR.1 to OR.4 (R.1 to R.4 clashed with Runtime Extensions), rules named Rule 1 to Rule 6.
