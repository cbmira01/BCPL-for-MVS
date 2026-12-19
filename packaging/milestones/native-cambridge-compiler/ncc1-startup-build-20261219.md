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

## JOB 524 — failed first build and corrected JCL

Owner-reported target evidence from JOB 524 (candidate a7c20c9,
original runner c52efb43; recovery ffb8edab):

- ASMAIN, ASSEC, ASLEV: IFOX RC 0; no flagged statements, severity 0.
- CEMPTY (ICINT20G): RC 12, INTCODE error at C=26884,
  completion CLASS=INTERPRETER PHASE=EXECUTION REASON=VARIABLE_TEXT.
- HEXASM, HEXLINK, HEXA, HEXB, HEXC: RC 0. Remaining compiler steps
  bypassed and job ended with JCL error. No candidate link or run accepted.
- Four identical START and four identical END banners were observed;
  this is one job occurrence, not four submissions. The previous
  recovery uniqueness check incorrectly rejected these duplicate lines.

The historical compiler selects CODE if that DD is supplied, regardless
of the direct-deck option. The ICINT20 character path rejects variable
text streams (CBRVERR); the NCC.1 direct compile supplied CODE DUMMY
unlike the accepted CBR.5 and installed ICINT20G direct compile decks.
Remove that DD and specify the established PS/FB80 SYSGO geometry.
This is a source-grounded correction, not yet verified as the cause
by a successful target compile. No compiler or runtime code change.
Use global COND=(0,NE) on every dumper step: a bypassed producer has
no RC and its temporary dataset cannot be opened. Preserve both raw
report and summary even if printer identity fails. Deduplicate only
identical full START banners; differing job occurrences still block.

Run a fresh build-only campaign at the corrected revision; do not
resume JOB 524 because the JCL changed and its failure is evidence.
Retain workarea/ncc1-startup-build-vlczjtt3 intact. Fourteen focused
host tests and nine build-only deck checks PASS. The three candidate
assemblies succeeded on the owner's bench, but compilation, private
native linkage and execution remain unverified.

## JOB 525 — independent export bounds

At b0b17ad3 the owner reported all 40 NCC1POS steps RC 0 including
six private links, assembler severity 0. Host validation stopped at
NCCOTHER. The owner decoded OTHER.fb80 and found end 80, G!150 at
offset 72 targeting byte 52, and the G!100 sentinel at offset 64.
CG370 READGN updates MAXGN for references. CGGLOBAL emits that value
before reading export numbers with READN. Both the candidate importer
and the host checker incorrectly used MAXGN as an export ceiling.

Validate the reference maximum and each export independently against
G!699 (byte offset 2796). Keep alignment, ownership, relocation and
address checks. The historical compiler is unchanged. Fifteen focused
host tests passed including the reconstructed JOB 525 trailer and
G!699/700 boundaries. Nine build-only decks passed preparation.
Preserve JOB 525. A fresh build is needed to assemble and link the
changed BCPLSECT. No candidate execution or panel acceptance yet.

## Revision notes

- 2026-12-19 — ChatGPT (GPT-6.2): recorded owner-reported submission
  acknowledgement, corrected the runner, and documented gated recovery.
- 2026-12-19 — ChatGPT (GPT-6.2): recorded returned JOB 524 results and corrected direct compile JCL, dump dependencies and repeated-banner handling.
- 2026-12-19 — ChatGPT (GPT-6.2) recorded JOB 525 and corrected independent export bounds.
