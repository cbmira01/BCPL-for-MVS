# Running project regressions

Start with the [coordinator](#project-coordinator) for all six families.
Use the [registry guide](../../tests/registry/README.md) to add a test.
The examples assume the repository root, Python 3, PyYAML and Git.

## Numbered native adapter

`run-suite` reads the YAML registry, validates native ownership,
and invokes existing `tools/bootstrap/run-production-regression` or
`tools/bootstrap/run-installed-r5-t1-regression` per selected native case.
It is a host-side selection/accounting adapter, not a replacement compiler,
JCL generator, MVS backend or MR10 runner. See [suite contract](../../tests/README.md).

Check offline with:

```sh
python3 -B -m unittest discover -s tools/checks -p 'test_stage2b_suite.py' -v
tools/tests/run-suite --check
tools/tests/run-suite --list
```

**`--run` submits JES jobs and requires separate authorization.**

## Project coordinator

`run-project-regressions` reads the [registry](../../tests/registry/README.md)
using Python 3 and PyYAML. It checks historical membership and order against
the existing adapters. Both host modes check the entire inventory before
showing the selection. Neither submits JES jobs.

```sh
tools/tests/run-project-regressions --check
tools/tests/run-project-regressions --list
tools/tests/run-project-regressions --list --suite bcpltime
tools/tests/run-project-regressions --list --suite mr10-probes
tools/tests/run-project-regressions --list --suite 004 --verbose
tools/tests/run-project-regressions --check --test 160 --test mr10/bytes
tools/tests/run-project-regressions --list --test 009-0014
tools/tests/run-project-regressions --list --family numbered-native
```

Use one type of selector per command. Repeat the option to select several
items. Keep historical names separate from owner numbers. For example,
`mr10-probes` retains eleven references and `004` owns six tests. Families
select by ownership. A test accepts its full registry identity or a permanent
alias. Duplicate selections, including two aliases for one test, are errors.

Use `--verbose` to see both identities, the adapter, unit and policy.
Test selection always shows those details. REQUESTED marks selected rows.
ADDITIONAL marks other rows in the same execution unit. For 009-0014 the
plan includes seven additional rows. All eight use the promoted runtime
adapter. A successful host check says nothing about the MVS verdicts.

Use the same explicit selectors with `--run` only after obtaining JES
authorization. First inspect the selection with `--list --verbose`.
The runner combines selected units in adapter order. It preserves the
registry order inside each adapter. A historical name keeps its original
campaign, including the MR10 continuation rules. Numeric owner selections
use the default fail-stop behavior. Overlapping named campaigns remain
independent. Owner selections run each shared unit once.

Supply `--profile production` or `--profile installed-r5-t1` when any
selected unit uses the numbered native adapter. Omit the option otherwise.
For example, numeric suite 009 includes numbered native tests and the
shared runtime integration job. It needs a profile. Test 009-0014 alone
uses the promoted adapter and takes no profile. A failure in any of the
eight integration outcomes fails the invocation, including when the
requested test passed. A failed or blocked adapter stops later adapters.
Use `--progress` during execution. Reserve `--verbose` for host operations.

The following examples **execute tests** and require separate operator
authorization. Native execution submits JES jobs; MR10 execution invokes
the existing interpreter-hosted compile-and-run workflow.

```sh
tools/tests/run-project-regressions --run --suite mr10
tools/tests/run-project-regressions --run --suite 004 --progress
tools/tests/run-project-regressions --run --test 009-0014 --progress
tools/tests/run-project-regressions --run --test mr10/bytes --progress
tools/tests/run-project-regressions --run --suite bootstrap --profile production
tools/tests/run-project-regressions --run --suite mr10 --suite bcpltime --profile installed-r5-t1
# Console progress without showing verbose JES/compiler output:
tools/tests/run-project-regressions --run --suite mr10 --progress
# Explicitly authorized JES printer/punch tests (cases 175–176):
tools/tests/run-project-regressions --run --suite bcplqsam --profile installed-r5-t1 --allow-device
```

Execution requires explicit suite, test or family selectors.
Selected numbered native suites require a common explicit profile:
`production` or `installed-r5-t1`.

The coordinator reads YAML. The MR10 panel export supports distribution
and the panel runner. The probe manifest supplies development recipes.
The six still-unverified MR10 Development Probes are excluded.

Suite `icint20g` (nine cases, `tests/registry/011-icint20g.yaml`) exercises the
installed interpreter `CAMB_LOAD(ICINT20G)` with the installed compiler image
`CAMB_INTCODE(RSTCOMP)`: X46 float literals, the D8 trailing-blank trim,
error/option behavior, the missing-GET diagnostic and the five malformed float
literals. It takes no `--profile`:

```sh
tools/tests/run-icint20g-regression --check     # host-only
tools/tests/run-project-regressions --run --suite icint20g --progress
```

Five further suites were promoted from the CBR.1 to CBR.8 round checks (index and
disposition of every round script: [promoted round tests](../../packaging/operations/promoted-round-tests-20261214.md)).
They share one runner, `run-promoted-suite <suite> --check|--prepare-only|--run`,
YAML registries under `tests/registry/`, and no `--profile`:

| Suite | Cases | What it protects |
| --- | ---: | --- |
| `icint20-interp` | 42 | the ICINT20 interpreter fixtures (completion class, phase, RC, result) |
| `native-float` | 5 | System/370 FP oracle probe; float programs vs the host model, both paths |
| `native-checking` | 30 | Original 12 checking cases and 18 paired counter and frame cases |
| `native-compiler-build` | 8 | the 11 restored compiler sections on both paths, static link to a job-private CBRCOMP (never run), object-deck and run checks |
| `native-runtime-candidate` | 17 | CBR.4 runtime services as job-private patches of the production sources |

```sh
tools/tests/run-promoted-suite native-float --check        # host-only, per suite
tools/tests/run-project-regressions --run --suite native-float --progress
tools/checks/run-promoted-suites-bench                       # offline checks, then all six, one command
```

Compiler-hosted jobs run `CAMB_INTCODE(RSTCOMP)` (`CAMBRIDGE_ICINT20_IMAGE` selects another
member) under an interpreter assembled in the job from the repository source, and link with
the installed `BOOT_OBJ` objects. They write no permanent dataset. Evidence:
`workarea/promoted-suites/<suite>/<stamp>/summary.json`. The coordinator passes complete
units to the promoted runner. An interpreter fixture can run alone.
The floating-point and checking jobs each require their full set of rows.
Compiler building has separate CBR8RDC and CBR5OBJ jobs. Runtime integration
requires its eight rows together. The remaining runtime scripts may run
individually. Replay still judges the complete saved compiler-build run.

MR10 tests retain their `category/name` identities. Native cases retain
their established numeric IDs. Each suite keeps independent outcome
counts and records, without creating a combined acceptance total.

Execution creates a private directory under
`workarea/project-regressions/` containing `summary.json` and individual
suite logs. The native runner additionally retains its original
per-case JES evidence under `workarea/test-suites/`.

The project summary retains the original adapter entries and case IDs.
`selectors` records the input and `scope` distinguishes historical from
ownership selection. Each selected adapter adds `registry_cases` with both
identities, owner, unit, policy, requested flag and outcome. An invalid or
missing receipt fails the adapter and leaves unverified outcomes UNKNOWN.
Adapters skipped after an earlier failure retain NOT_RUN. Each adapter has
its own `owner_counts`. Ownership runs also report counts by owner across
adapters. Historical campaigns keep their counts separate.

With `--run --progress`, each reported MR10 or native case result is
printed to the WSL console as it arrives (`PASS`, `FAIL`, `SKIP`, or
`BLOCKED`, with its original case ID and registry display). Full compiler/JES details still go
to the suite logs. Python child output is unbuffered in this mode to
make updates timely. Without `--progress`, only suite-level status is
shown. The flag is invalid with `--list` or `--check`; it neither
authorizes JES nor changes device opt-in. The project summary records
`progress` separately from `allow_device`.

The project summary distinguishes `PASS`, `FAIL`, `BLOCKED`,
`NOT_RUN` and `NOT_SELECTED`. The MR10 runner reports PASS and FAIL,
not SKIP/BLOCKED, so its unavailable categories remain `null`.

Execution stops before launching another suite when a selected suite
fails or is blocked. The coordinator strips inherited JES punch-resume
settings. By default, BCPLQSAM device cases 175–176 report BLOCKED.
With separate device authorization, use `--allow-device` only on a run
that includes 175 or 176. The coordinator passes this flag solely to the
BCPLQSAM adapter. It rejects the flag on host operations and any selection
without a device case. For case **175
only**, this opt-in also enables a **guarded single `$S PUN1`** when
`PUNCH1` is paused (`P=Y, Q=B`) and a fresh JES2 queue display shows
only the current case's `Q4PUNCH` job. Unrelated queued class-B work,
an unverified queue/device state, or a missing target job blocks the
writer start; the runner does not flush the queue or retry a failed
start. The exact new 172-byte image and target JES job receipt remain
mandatory. Case **176** never starts the punch writer. The project
summary records `allow_device`.

The coordinator does not check installed MVS objects or submit jobs
during `--check` or `--list`. A successful manifest check is not
evidence of native MVS execution.

The MR10 panel remains in `mr10-kit-compiler/tests/`.
Its established runner remains `tools/mr10/run-regression-panel`.

Host-only unit tests:

```sh
python3 -B -m unittest discover -s tools/checks -p 'test_stage3_coordinator.py' -v
python3 -B -m unittest discover -s tools/checks -p 'test_stage2b_suite.py' -v
python3 -B -m unittest discover -s tools/checks -p 'test_qsam_punch_writer_guard.py' -v
```

## Native Cambridge Compiler equivalence

Suite `017` (`native-compiler-equivalence`) owns 18 tests in the
`native-cambridge-compiler` family. It compares restored and native
compilation through IFOX00 and direct object generation. See the
[registration record](../../packaging/milestones/native-cambridge-compiler/ncc2-registry-20261222.md)
for scope and evidence boundaries.

These checks are offline. They need no previous campaign directory.

```sh
tools/tests/run-project-regressions --check --suite 017 --verbose
tools/tests/run-project-regressions --list --test 017-0017 --verbose
tools/tests/run-native-compiler-equivalence --check
```

The adapter prepares templates with placeholder INTIN and transfer data.
It requires a clean tracked checkout for execution, an idle JES, the MR10
build inputs, BOOT_INTCODE, ICINT20G, RSTCOMP and BOOT_OBJ. Use the coordinator
for individual selections. Selecting any compiler group runs all four groups
for the export inventory. Selecting any visit mode runs all three modes.
A full selection submits up to 18 private jobs. An individual application
uses two jobs, a compiler selection uses five and a visit selection uses
three. Multiple selections share NC2CGB. No profile or device flag applies.

Only after explicit operator authorization for the full campaign, use
`tools/tests/run-project-regressions --run --suite 017 --progress`.
Inspect the coordinator summary, including additional outcomes, and
`workarea/native-compiler-equivalence/run-*/` for redacted plans, the
candidate image, JES receipts, reports, raw decks, maps and verdicts.
Preserve incomplete evidence and investigate an unconfirmed submission
before any retry. The adapter stops at the first failed job.

## Read-only JES overhead timing trial (10 November 2026)

`tools/tests/profile-native-jes-overhead` analyzes **existing**
`run-project-regressions` evidence and the Hercules printer file.
It does **not** submit JES, change installed MVS datasets, change runner
behavior or rerun tests. Host-only tests:

```sh
python3 -B -m unittest discover -s tools/checks -p 'test_profile_native_jes_overhead.py' -v
```

From the repository root, with the previously accepted 10 November
evidence still available in `workarea/`:

```sh
tools/tests/profile-native-jes-overhead \
  --evidence workarea/project-regressions/20261110T020053Z-70445-vk1narmi
```

The default sample is numbered native cases **00, 01, 053, 126, 141,
160**. Use repeated `--case N` to select other native cases 00–162,
or `--bench 0` to omit subprocess benchmarking. The prototype does
not yet handle BCPLQSAM 163–176, whose compiler and native logs use
different naming and evidence paths.

For each requested case, the trial correlates `JOB n` entries from
the retained native execution log with `RGnnnC/L/R` jobs in the printer
stream, then compares approximate host wall time (case log mtimes)
against the `IEF403I`/`IEF404I` MVS start/end difference. `OTHER`
is **not** a pure JES overhead measurement: it includes host preparation,
polling, report validation and whole-second MVS clock resolution.
The printer scan selects the **last matching job-number/name occurrence**,
which can be superseded by later JES activity; compare the job identities
before interpreting results. Missing or ambiguous durations are reported
as `n/a`. The optional benchmark times normal `job-summary` calls
against the current complete printer file; it does not change that tool.
This is diagnostic evidence, not regression acceptance.

## Native regression printer-window default

The [10 November six-suite verification](../../packaging/operations/maintenance/jes-printer-window-six-suite-verification-20261110.md)
records 194 PASS, zero FAIL, one expected SKIP (083), and 9m17s
wall time with the offset-based reader explicitly enabled. The
[owner-directed default decision](../../packaging/operations/maintenance/jes-printer-window-default-decision-20261110.md)
promotes that already-tested reader to the **default for numbered native
regressions 00–176**, without changing the generic JES tooling defaults.

- Unset `BCPL_PRINTER_WINDOW_TRIAL` (or set it to `1`): use the
  pre-submission byte-offset reader for Cambridge compilation and native
  IFOX/IEWL/GO JES verification.
- Set `BCPL_PRINTER_WINDOW_TRIAL=0`: explicitly request the legacy
  full-printer-file reader for a native regression.
- Both profiles and direct numbered-regression harness calls follow this
  default; independently invoked `tools/bootstrap/compile-mvs` and generic
  `tools/mvs` utilities retain their established defaults.
- BCPLQSAM cases 163–176 use a bounded native-job report cursor; their
  physical Hercules punch/printer capture checks retain separate offsets.
  MR10 and MR10 probes retain their independent readers.
- Invalid/rotated cursors still fail closed, without legacy fallback.
  The default **does not grant** device authorization; cases 175–176
  still require `--allow-device` through the suite coordinator.

Host-only checks (no JES submission):

```sh
python3 -B -m unittest discover -s tools/checks -p 'test_printer_window*.py' -v
tools/tests/run-project-regressions --check
```

## CO.5 — native coroutine suite

`coroutines` owns test IDs 177–189 with private source-selected CO.2–CO.4
candidate assemblies and BCPL library. Exact oracles and each individual
Cambridge/IFOX/IEWL/GO/JES receipt are checked by the native coordinator.
The `--suite coroutines` project selection runs 13 independent cases without
assigning public globals, modifying installed BOOT_OBJ or changing existing
suite identities. An actual JES run and acceptance remain separate evidence.

## CO.6 — Interpreted/native coroutine comparison

The additional project suite selector `mr10-coroutines` runs the five original owner-accepted `10-coroutines/` MR10 Development Probes via the existing interpreted runner with their unchanged goldens and JES checks. It does **not** duplicate or renumber the 11-case `mr10-probes` selection, the ordinary 12-case `mr10` panel, or the 13-case native `coroutines` suite (177–189).

The original `10-coroutines/fixed-stack-producer-consumer` is a genuine, known interpreted `CODE=-1` FAIL under canonical COBOOT first-activation semantics. It remains FAIL, not an expected PASS, SKIP or XFAIL, so `mr10-coroutines` currently cannot truthfully report all-PASS. The named coroutine runner completes its final two cases after this specific failure. The coordinator stops before later suites. Execute the native `coroutines` selection separately to collect its independent MVS receipts. Cross-compiler equivalence is not proved by running the two suites without matched source/oracles. See [CO.6 common contract](../../packaging/milestones/coroutines/co6-common-coroutine-contract-20261116.md).

Host-only contracts: `tools/tests/run-project-regressions --check` and `python3 -B -m unittest discover -s tools/checks -p 'test_co6_coroutine_suite.py' -v`. MVS runs require `--run`, and native `coroutines` additionally requires `--profile production` or `--profile installed-r5-t1`.

### CO.6 known first-activation failure evidence collection

Only the `mr10-coroutines` coordinator selection opts in to
`--continue-known-fixed-stack-failure`. The MR10 runner may continue to later
cases only if the original fixed-stack case has the exact known
interpreted `CODE=-1` diagnostic, compiler/runner RC=0 and a unique
JES job ID. The fixed-stack case and **entire suite remain FAIL**.
All other failures are fail-stop, and the eleven-case
`mr10-probes` selection retains its existing default. This makes
`resumeco-chain` and `create-delete-static-pool` observable in the
same new-suite campaign without hiding the original exception.

## CO.6 paired interpreted/native application candidate

`tools/coroutines/run-co6-pair.py --run` submits independent interpreted
MR10 and native Cambridge/IFOX/IEWL/GO paths, using
`packaging/milestones/coroutines/candidates/co6-pair/` and one exact
11-record oracle. Its `--check` mode is host-only. The native
linker path reuses the accepted CO.3 deletion adapter with pinned source
inputs and does not install or overwrite BOOT_OBJ. Full logs and
structured results go under `workarea/co6-pair/`; normal console output
is limited to per-engine status and evidence location. Both engines must
PASS for an overall PASS; an MR10 failure never suppresses the native
submission. The `co6-pair` and `co6-nested` fixtures each have an owner-reported independent MVS PASS. They are now promoted into the `coroutine-contract` regular project suite, whose own new coordinator run remains pending MVS verification.

## CO.6 — second paired nested coroutine MVS candidate

`tools/coroutines/run-co6-nested.py --check` validates source/oracle
contracts without contacting MVS. `--run` executes both interpreted
MR10 and native System/370 independently, retaining exact records,
zero-return-code job steps and source evidence in
`workarea/co6-nested/`. The separate paired contract uses 18 ordered
`CO6NEST` records and exercises two-worker nested suspension,
busy-target refusal, RESUMECO parent transfer, deletion and reuse.
The tool reuses the verified first-pair driver without editing it or
writing installed MVS objects. Source inputs and host tests are
verified; **actual MVS execution remains outstanding**.

## CO.6 regular cross-compiler regression suite

The newly registered `coroutine-contract` project suite contains exactly two source-pinned paired cases: **`co6-pair`** (11 output records, single-worker re-entry) and **`co6-nested`** (18 output records, two-worker parent-chain, nested continuations and delete/reuse). It dispatches the accepted `tools/coroutines/run-co6-pair.py` and `run-co6-nested.py` unchanged through `tools/coroutines/run-co6-contract-regressions.py`.

The registry `tests/registry/010-coroutine-contract.yaml` pins both case identities, source runners and oracles. `tools/tests/run-project-regressions --check` validates the paired sources without JES work. `--run --suite coroutine-contract` submits MVS work (MR10 plus Cambridge/IFOX/IEWL/GO per case), validates complete separate receipts, and provides case names with `--progress`. This suite **does not need** the native-only `--profile` option, because each paired candidate already owns its proven native compilation/linkage profile. Failure stops later cases and returns nonzero. The original `mr10-coroutines` suite continues to report the qualified manual-frame FAIL and cannot be hidden by the new green-contract suite. At the time of initial integration the first MVS coordinator run was
pending; the later DR.5 supported campaigns included both paired cases.

## CO.6 supported versus historical MR10 coroutine selections

`mr10-coroutines-supported` selects five **valid-domain** interpreted
MR10 cases. The first four use the existing accepted
`run-dev-probes` strict golden/JES verifier; the fifth compiles
`fixed-stack-co0-candidate.bcpl` under canonical ICINT19 and verifies
its independent exact ten-record oracle, ten zero-RC JES steps and
three zero-valued compiler/generator/RUN completion codes. The supported
registry is
`tests/registry/002-mr10-coroutines-supported.yaml`.
The suite retains evidence in `workarea/mr10-supported-coroutines/`
and its accepted subreceipt in `workarea/mr10-probes/`.
Use `--suite mr10-coroutines-supported` to select it in
`tools/tests/run-project-regressions`. At initial integration its MVS PASS was pending; the later DR.5
supported campaigns included all five valid-domain cases.

`mr10-coroutines` still selects the **five original historical**
coroutine probes and retains the original fixed-stack failure as
**one genuine FAIL**; no source/golden or status was changed.
The six regular project suites and `coroutine-contract` also remain
unchanged. Never combine historical diagnostic FAIL outcomes into the
regular PASS total without explicitly distinguishing the separate
execution groups.

## DR.5 permanent Bootstrap compatibility coverage

Bootstrap now includes IDs 190–192 in addition to 00–145. The existing
coordinator and both native profiles select all three through the registry.
190 independently compares FB132 records, 191 exercises actual Cambridge
option replay (H600 compile-only), and 192 requires two independent native
units from one source stream. All use resident CAMBCOMP and read-only BOOT_OBJ;
no new suite, no device opt-in, no persistent installation. Focused and full
production-profile MVS regression passed after CAMBBLD JOB 9925. The
[DR.5 verification record](../../packaging/milestones/documentation-refactoring/candidates/compiler-verification/README.md) reports 211 PASS,
0 FAIL, 1 expected SKIP (083), 0 BLOCKED. Historical campaign totals stay as
recorded. See [case inventory](../../tests/README.md).

## DR.5 BCPLIO guard case

Bootstrap additionally owns 193 (150 Bootstrap cases). At that stage
there were 194 total native IDs; cases 194–197 subsequently raised the
numbered inventory to 198. Private
candidate JOB 363, BLDIOFIX JOB 366 and installed case 193 passed. The
[subsequent supported campaign](../../packaging/milestones/documentation-refactoring/dr2-runtime-library-manual-migration-20261125.md) reported 212 PASS and one expected
SKIP (083), zero FAIL/BLOCKED. The earlier 211-pass campaign remains
historical evidence. The dedicated
`tools/checks/run-dr5-bcplio-fix.py` driver first verifies a private canonical
source-selected IFOX/IEWL/GO, and only in explicitly selected rebuild mode
stages and installs BCPLIO with object readback/IEBCOMPR before ordinary 193.
The existing installed profiles use the ordinary installed object, not the
private source-selected diagnostic.

## DR.5 registrar contract probe and numbered cases

The permanent direct MVS assembler probe in
[`bootstrap-toolchain/probes/dr5-registrar/`](../../bootstrap-toolchain/probes/dr5-registrar/README.md)
checks eighteen exact status/publication assertions and reverse-order/once
finalization. JOBs 798/801/802 passed private, installation/comparison and
installed gates. The separate `tools/checks/run-dr5-registrar-fix.py` driver
remains available for guarded installation or full focused verification.

The regular Runtime Extensions suite now includes 194–197 (17 cases).
The numbered runner links installed BOOT_OBJ(BCPLRGS) in both native
profiles, using separate derived assembler probes, no permanent writes.
Each retains its own JES evidence in the run-scoped native logs.
The last accepted eight-suite campaign has 212 PASS and one expected
SKIP 083. The expanded Runtime Extensions production run passed all 17
cases, including 194–197. The then-expanded consolidated eight-suite target
was 216 PASS and one expected SKIP; no such single run reported. See [DR.5 registrar evidence](../../packaging/milestones/documentation-refactoring/dr2-extension-manual-migration-20261125.md).

## DR.5 installed BCPLQSAM selection/exclusion

The focused [driver](../checks/run-dr5-qsam-installed.py) uses existing
cases 163 and 146, installed Core Runtime/Base Library and BCPLRGS,
resident EXT_MAC and selected EXT_OBJ(BCPLQSAM). The owner-reported
compiler JOBs 1260/1262 and native JOBs 1261/1263 passed. The driver
checks actual compiler/IFOX/IEWL/GO results, selected and unselected maps,
registry lengths and exact GO records. No permanent PDS writes, device
operations or installed record I/O. This is supplemental evidence, not
an extra suite. The subsequent DR.5 integration extends cases 163–176 to
installed mode under the existing `installed-r5-t1` profile; the first
full installed run passed all 14 cases. See the
[DR.5 evidence](../../packaging/milestones/documentation-refactoring/dr2-extension-manual-migration-20261125.md).

### DR.5 — BCPLQSAM dual-mode regression

The existing profile names and all 14 original QSAM IDs remain unchanged. The
production profile builds source-selected QSAM; the installed profile
uses resident BOOT_OBJ, EXT_MAC and EXT_OBJ members. Only the application,
registry and independent I/O test programs are assembled in installed mode.
Existing exact record oracles, independent IFOX verifiers, expected STOP
codes, temporary DDs and device guards remain in force. Installed IEWL
maps must prove QSAM selection and extent/registry sizes, and exclude
unselected extensions. The R.5 verifier additionally rejects QSAM sections
in its own maps, including the empty-registry case 146. Before installed
QSAM compilation the runner generates all fourteen synthetic deck shapes
in both modes; this is a host preflight, not MVS proof.

Initial installed suite execution passed all 14 cases at c96523d970d4,
including both device cases. Prior case 146 passed the strengthened
exclusion check. The focused JOBs 1261/1263 remain supplemental evidence;
no new unique identities or single consolidated full-project run claimed.

### DR.5 — QSAM private fault cases

198–200 extend the BCPLQSAM suite to 17 numbered cases. Both profiles
run these three as explicitly private diagnostics using fresh compilation,
temporary source-selected QSAM and no permanent PDS writes. The ordinary
163–176 execution modes and JES device opt-ins do not change. The runner
validates all three synthetic diagnostic decks before native compilation
and captures separate pre-JES console/hardcopy cursors; exact job-bounded
WTO sequences plus BCPL and JES evidence are mandatory. Expected GO RC=8
for 200 is a deliberate finalizer qualification, not a failed assertion.
Run the three together with `--case 198 --case 199 --case 200`; no device
opt-in needed. Initial MVS run passed 198–199; case 200 JOB 1300 native
behavior passed but its registrar WTO was rejected by the host parser.
The corrected validator supports read-only retained evidence replay using
`--review-combined` on the case 200 attempt directory; replay passed at e9f0f7380fcf. The original 2 PASS / 1 FAIL receipt remains unchanged.
Across eight supported suites
the new expected total is 219 PASS and one expected SKIP (220 selected).


## Reading a result

Open the printed SUMMARY path under `workarea/project-regressions/`.
Match revision, selectors, profile, requested and additional outcomes,
then follow the adapter logs to the job IDs, step codes and actual output.
Keep the whole evidence directory on failure. Judge suites separately.

- PASS requires the adapter's complete evidence. OBSERVED is provisional.
- SKIP for 083 is historical. BLOCKED for 175 and 176 requires a separate
  device decision. Never start the punch manually to clear a blocked case.
- A FAIL on 003-0001 remains a FAIL. Round C anticipates CODE=-1 there.
  The named coroutine selection continues. The named probe selection
  leaves the last three NOT_RUN. The corrected case is 002-0005.
- Preserve the registrar receipts for 194–197. Use BCPLTIME for 160 and 161.

Use `run-project-regressions` for routine work. The RTR.3 bench driver and its test were
retired in the Cleanup milestone (2026-12-27); they remain in Git history and the
[RTR.3 bench record](../../packaging/milestones/regression-test-registry/rtr3-bench-20261215.md).

## NCC.3 carried checks

The approved Batch F selection contains 47 identities in 15 jobs.
Validate the registry and prepare decks before requesting JES authorization.

```sh
tools/tests/check-registry
tools/tests/run-project-regressions --check --suite 014 --suite 018 --suite 019 --verbose
tools/tests/run-promoted-suite native-checking --prepare-only
tools/tests/run-promoted-suite native-section-contract --prepare-only
tools/tests/run-promoted-suite core-runtime-diagnostics --prepare-only
```

After explicit operator authorization, use
`tools/tests/run-project-regressions --run --suite 014 --suite 018 --suite 019 --progress`.
Keep the coordinator summary and the three evidence directories under
`workarea/promoted-suites`. The new jobs use installed ICINT20G/RSTCOMP,
private links where needed and printer cursor evidence. Leave the image
override unset for Batch F. No production installation is performed.

- 014 preserves the original 12-case job. Selecting any of 0013–0030
  schedules both NC3FRMD and NC3FRMT. Both paths must pass for each
  verdict. RF1 through RF6 alone expect RC36 in each job. The existing
  promoted-bench selection gains these two jobs.
- 018 runs five independent size jobs, NC3DEPS, NC3STAT and NC3NAME.
  The 4095 budget aligns to 4096. Check CG317, IFO196 and IEW0461
  with the exact expected steps and codes. The dependency and static
  units each report their constituent identities.
- 019 independently selects NC3DEBUG, NC3FULL, NC1BOUND or NC3STATD.
  Only the last uses instrumented BCPLIO. The first two compare output
  records and EOF, and NC1BOUND verifies live compiler exports.
- 018 and 019 belong to native-cambridge-compiler alongside 017. They
  are outside promoted-bench. To avoid repeating 017 use the explicit
  three-suite selection above.

## NCC.5 native build cycle (suite 021)

Suite 021 `native-build-cycle` runs four jobs, NCCRT, NCCAPP, NCCREB and NCCMOD, on the
installed native compiler alone. It needs `CAMB_LOAD(CBRCOMP)` and populated
`CAMB_LIBRARY`, `CAMB_ASM` and `CAMB_JCL`; it does not use ICINT20G or RSTCOMP. Each
identity is one job and may be selected on its own.

```sh
tools/tests/check-registry
tools/tests/run-promoted-suite native-build-cycle --prepare-only
```

After explicit operator authorization, run `tools/tests/run-promoted-suite native-build-cycle`
(or `tools/tests/run-project-regressions --run --suite 021 --progress`). The jobs write
only job-private temporaries and `CAMB_OBJ`; nothing is installed. A failing identity
reports the judge's reason (`tools/checks/judge-ncc5`).
