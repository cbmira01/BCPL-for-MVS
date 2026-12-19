# NCC.1 — Startup verification, build/link evidence stage

**Status** — AUTHORIZED by the owner, 19 December 2026 EST. Runner prepared;
MVS results pending. NCC.1 remains OPEN.
**Prepared by** — ChatGPT (GPT-6.2), 2026-12-19; owner approved the
job-private startup verification campaign and commit/push.

Base candidate: `a7c20c944f7cb6f300d6bf44565bf04a5965f6e9`.
The [startup candidate](ncc1-startup-20261219.md) and approved
[execution contract](ncc0-execution-contract-20261218.md) govern this panel.
No production installation, permanent dataset write, device operation
or CBRCOMP build/run is authorized by the startup-panel approval.

## First stage

Use `tools/checks/run-ncc1-startup-build --build` on the owner's WSL
bench after updating main. The runner checks a clean tracked checkout
and JES idle; prepares all nine job-private decks from the existing
startup preparer; begins with NCC1POS, then the eight rejection/link
cases. It stops on failed or incomplete evidence rather than retrying
or permitting dependent work. No candidate application executes in any
of these jobs, not even when the link editor succeeds. Only the
installed ICINT20G/RSTCOMP, IFOX, IEWL, IEBGENER and the already tested
CBR.5 raw FB80 dump utility execute. BOOT_SOURCE and BOOT_OBJ are read
only. Temporary datasets expire at job end.

The six positive links reuse the same private object decks, in both
physical orders where specified. The CBR.5 dumper emits exact hex for
each private object into the job report before link-edit, without
rewriting the object records. The runner preserves the binary decks,
link maps, redacted JCL, revision, job IDs, cursor-scoped JES reports,
summary, and calculated inventory/hash under a new private
`workarea/ncc1-startup-build-*` directory.

The independent host checks on *actual* target output require:

- Exact executed-step inventory and RCs; interpreted compiler completion
  code zero for each compiler step. The unresolved-external control
  requires expected RC 4 or 8 and the named NCCMISS diagnostic.
- ESD/TXT/RLD/END framing, section names, physical SD lengths, and
  compiler prefix/end/trailer bounds, with actual local export relocations.
  The intentionally malformed BADSEC decks instead require physically
  backed extents and their expected malformed offset/relocation.
- Exact expected application exports, ordinary BLIB G!3 versus
  COMPBLIB G!112 ownership, and the section-table relocation targets.
- Each successful IEWL map must supply the selected private sections at
  their object SD lengths, required installed runtime control sections
  (BCPLRGS contributes RGINIT and RGFINI), the correct entry address,
  aligned in-range extents, the intended physical order, and no
  unresolved symbols.

An absent, ambiguous or incompatible report fails the gate. The runner
does not declare the runtime-rejection scenarios passed: this stage
only proves their construction/link boundary.

`--check` is offline and emits no JCL to JES. `--replay <report-dir>`
rechecks the saved evidence without submitting. No authenticated JCL is
retained by the preparer; transient job cards use the owner's local
configuration, and spool evidence stays private. Do not put the spool
or FB80 decks in Git.

## Second stage (pending this evidence)

Review the actual first-stage compiler and assembler output, object
inventories and link maps. Use a binary-safe job-private replay of the
verified FB80 objects, with the same read-only installed dependencies and
link selection, for the separate execution pass. Confirm the replay
and link geometry before executing any candidate START. Do not rebuild
unverified objects and imply they are the previously verified bytes.
Finalize the execution replay runner after the first-stage reports
establish the actual object/card and linkage evidence. No persistent
dataset is needed for this staging approach.

The startup-pass and seven controlled RC 16 rejection oracles remain in
the [candidate record](ncc1-startup-20261219.md); the unresolved external
does not have a run step. Runtime services and actual CBRCOMP execution
remain later gates.

## Agent verification

- `tools/checks/run-ncc1-startup-build --check`: nine build-only decks PASS.
- `python3 -B -m unittest discover -s tools/checks -p 'test_ncc1*.py' -v`:
  nine PASS (five original and four new host checks). New tests cover
  build-only selection, physical extent/trailer rejection, synthetic
  fixture validation, and prerequisite-failure gating.
- No target submission or MVS observation by the agent. The owner runs
  this stage and reports the result.

## First operator report and recovery — 19 December 2026

At c52efb43 the operator ran the authorized build stage. Host deck
checks passed; the operator's saved submission log identifies
`JOB 524` (NCC1POS), and two fresh JES idle inquiries were CLEAR
after the runner stopped. The submission was acknowledged. The
runner incorrectly required bare digits in stdout, although
`submit-jcl` prints `JOB <number>`. No result from JOB 524 has yet
been accepted, and the other eight jobs have not been submitted.

The runner now parses the actual acknowledgement contract. Use
`--resume workarea/ncc1-startup-build-vlczjtt3` to recover existing
jobs from their original cursor and saved acknowledgement, checking
the original source revision, JCL and plan. The runner never submits
an existing job directory again; a missing or ambiguous receipt
blocks progress. Only absent jobs following fully validated
prerequisites are submitted. Keep the original workarea evidence.

Agent checks: all nine build-only decks and twelve focused NCC.1
host tests PASS, including the acknowledgement and recovery cases.
No agent-side MVS execution; first-stage target verdict still pending.

## Revision notes

- 2026-12-19 — ChatGPT (GPT-6.2): recorded owner-reported submission
  acknowledgement, corrected the runner, and documented gated recovery.
