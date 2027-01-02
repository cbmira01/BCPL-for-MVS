# Regression Test Registry

The [RTR.0 contract](../../packaging/milestones/regression-test-registry/rtr0-contract.md)
defines ownership and historical selections. The coordinator now reads the
registry and compares every historical selection with the existing adapters.
Suite, family and test selectors apply to listing, checking and execution.
The YAML files have no JES authority. See the [operator instructions](../../tools/tests/README.md)
for execution profiles and explicit authorization requirements.

## Check a checkout

Run from the repository root with Python 3, Git and PyYAML, already used by the
[distribution tools](../../tools/distribution/README.md). The default runs all
registry checks. None of these commands submit jobs.

```sh
tools/tests/check-registry
python3 -B -m unittest discover -s tools/checks -p 'test_registry*.py' -v
```

| Option | Scope |
| --- | --- |
| `--check` | YAML, frozen identities, gates, adapters, dependencies and manifests |
| `--parity` | Compare observed inventory to the frozen crosswalk and both compact command outputs to the RTR.2 baseline |
| `--history` | Check base contracts and resolve citations in tracked records |
| `--history --verbose` | Also show the file, line, alias and resolved identity |

A failure returns a nonzero status. Inventory totals describe coverage.
Report actual outcomes separately by suite. The DR.5 gate list includes four
distribution checks, the original five gates and a full registry check.
Validation compares the gate order without executing the entire workflow.

## Find a test

Read [suites.yaml](suites.yaml) first. Each suite points to its own file.
Quote suite numbers, local numbers and numeric legacy IDs. Preserve the spelling
of each alias, including leading zeros. A test has one owner and one permanent
identity. Keep both identities visible until the owner retires dual display.

For example, `007-0002 bcpldemo-bcpltime (160)` belongs to BCPLTIME.
`mr10/bytes` is an explicit secondary alias for `data-movement/bytes`.
The reader never guesses a category. For a loaded registry, `registry.select("004")`
returns the six owner identities, while `registry.select("mr10-probes")`
returns eleven references in historical order. A selection of `owned` reuses
the owner's order. Four named selections require explicit lists.

## Host planning

The [planner](../../tools/tests/registry_plan.py) accepts one selector type per
call. Named suites preserve separate historical campaigns. Numeric suites
and families select owners in registry order. Test IDs and permanent aliases
select in request order. Repeated references to one test are rejected.
Keep numeric and named suite scopes separate.

Each planned invocation lists the requested tests and the full set of
outcomes its adapter must account for. These are identities, never observed
verdicts. Selecting two members of one shared unit schedules one invocation
within that ownership plan. Empty input describes the historical listing
and grants no authority to run it.

The [compact baseline](../../packaging/milestones/regression-test-registry/rtr2-baseline-20261215.md)
pins the public suite order and labels. Independent adapter checks and frozen tables
supply independent expectations. The live coordinator supplies only observations.

## Execution contracts

A unit is the invocation needed for a verdict. A wrapper may run multiple units.
The index defines shared units once. Individual units use the suite defaults
and the row's prerequisites. Use `execution(identity)` to obtain the effective
adapter. In particular, 009-0014 through 009-0016 share the promoted integration
invocation with five tests in 016. Preserve all eight outcomes.

For historical named selections the coordinator's existing wrapper and stop
rules still apply, including MR10 probes selected across owner boundaries.
The original fixed-stack case remains a real FAIL. Only round C anticipates
that failure in its gate description. Verify the actual failure reason, CODE,
preceding outcomes, unrun tail and suite RC before accepting a campaign.
The supported correction has a separate identity. The six unverified probes
remain in the development manifest only.

Only numbered native profiles correspond to the coordinator's `--profile`.
Other profile names describe the fixed execution context. Prerequisites describe
what the adapter needs. The host check cannot establish resident MVS readiness.
Preserve the 083 SKIP, device opt-in for 175 and 176, the guarded punch start
and registrar evidence for 194–197. No gate grants device authorization.
YAML supplies native tags, oracle paths, ICINT20G step and PARM, promoted
check descriptions and MR10 panel inputs. Drivers retain executable judgments.
The probe TSV retains DD bindings, modules and verification state.

## Maintenance

Append assignments without renumbering or recycling aliases. Use lists for
multiple sources. Supply a reason for every nonstandard policy. A new shared
unit must identify its adapter and match its engine, profiles and prerequisites.

### Add a suite or test

1. Allocate the next unused quoted suite number and local test number.
   Include retired numbers in the search. Keep the three and four digit widths.
2. For a new suite append its entry in `suites.yaml` with a short `label`,
   family, runner, engine, profiles and matching file name. Add its selection,
   usually `owned`. Append explicit named references in their intended order.
3. Put the source and oracle in the fixture area. Add the row with a stable
   name, legacy ID, fixture, prerequisites, unit and policy. Include the
   fields used by the adapter. Preserve leading zeros and old spellings.
4. Reuse an adapter only if it can run and judge those inputs. Check
   `registry_adapters.py`, coordinator dispatch, evidence parsing and the
   runner's supported cases. A registration alone cannot enable a new engine.
   Use temporary unit tests for new forms. Never assign NCC or BSL numbers
   before the corresponding work is approved.
5. Register shared units in the index. Exercise a partial request and a
   failed additional outcome. Keep gate membership explicit. Update the
   gate contract and relevant workflow together when membership changes.
6. Run the checks above and inspect the detailed plan. Compare the runner
   inputs before seeking JES authorization. Record revision, build inputs,
   profile, jobs, step codes, logs and verdicts per invocation after the run.
   Obtain separate device approval when needed.

The original RTR.0 owners and named selection prefixes remain protected.
The compact baseline protects the order and labels of the original suites.
Never update those snapshots to make a change pass. The adapter input
digest in `test_registry.py` covers only the original rows.

### Retirement and compatibility

For an approved retirement outside the frozen baseline, remove the row
from active tests and explicit selections. Keep `test_no`, `legacy_id`,
all `aliases` and a `reason` under the suite's `retired` list. Retain
historical evidence. Remove unused shared units and reconcile gates.
The suite must retain an active test. An alias still resolves for history
and cannot select a retired test for execution. Never recycle a number.

After an approved MR10 panel input change run `tools/tests/export-mr10-panel`.
Review and commit the generated TSV with YAML. Distribution and installation
read that file alongside the panel JCL. The validator checks its exact bytes.
Keep development recipes separate. Six unverified probes have no active IDs.

Historical scanning covers tracked Markdown, TSV, text, reStructuredText and
log files outside the registry and its migration records. It recognizes fixture
names, explicit numeric case/test/regression references and ranges, known
textual IDs, MR10 aliases and promoted identifiers. Numeric prose follows the
native runner's display convention. It does not infer identities from isolated
numbers such as JOB IDs. The four documented non-case phrases are narrowly
scoped in `registry_history.py`. Review unfamiliar citation formats separately.

## NCC.3 ownership

The registry contains 21 suites, 379 owned identities and 388 ordered
references. Suite 014 retains its first twelve cases and adds an 18-case
shared unit requiring direct and IFOX00 execution. Suite 018 owns 13
section checks. Suite 019 owns four maintained diagnostic and binding
checks. Both use the promoted runner under the native-cambridge-compiler
family. The historical 016 candidate and 017 caller/helper retain their
existing owners. See the [operator instructions](../../tools/tests/README.md#ncc3-carried-checks).

## NCC.4 ownership

Suite 020 `native-self-compilation` owns two identities that share one job,
NC4FIX, under the native-cambridge-compiler family (job-private, no `--profile`).
020-0001 is the fixed point: the seed, CBRCOMP1 and CBRCOMP2 produce identical
objects on both paths and the load modules differ only in the linkage editor
time stamp. 020-0002 is the three fixtures compiled by the four compiler load
modules and run to their markers. Like 018 and 019 the suite stays outside the
promoted-bench gate and is selected by suite name.

## NCC.5 ownership

Suite 021 `native-build-cycle` owns four identities, one per job, under the
native-cambridge-compiler family (job-private, no `--profile`). Unlike 018 to 020 it
needs neither ICINT20G nor RSTCOMP: it runs the installed `CAMB_LOAD(CBRCOMP)` and the
members staged in `CAMB_LIBRARY`, `CAMB_ASM` and `CAMB_JCL` from Git. 021-0001 (NCCRT)
builds the runtime objects and `NCCLIB` and proves `NCCLIB` defines BLIB. 021-0002
(NCCAPP) compiles, links and runs three fixtures on both paths. 021-0003 (NCCREB)
recompiles the compiler's sections with the rebuilt compiler and requires eleven equal
object comparisons. 021-0004 (NCCMOD) does the same with one controlled source change
and requires the changed message exactly once. The jobs are generated by
`tools/checks/prepare-ncc5.py` and judged by `tools/checks/judge-ncc5`. Like 018 to 020
the suite stays outside the promoted-bench gate and is selected by suite name.

Suite 022 `bsl-strings-conversion` owns two identities, one per job, for BSL.1 (BCPL
Standard Library strings and conversion): `bsl-direct` (BSL1A) compiles the BSLSTR and
BSLCVT sections on the direct path and `bsl-text` (BSL1B) on the text path. Each job builds
two test applications, links them with generated section address tables and runs them; the
pass lines carry the case totals counted from the test sources. Everything is job-private;
nothing is installed. Run: `tools/tests/run-promoted-suite bsl-strings-conversion`.

Suite 023 `bsl-math-arrays` owns two identities, one per job, for BSL.2 (mathematics, bit
operations and arrays): `bsl2-direct` (BSL2A) compiles the four BSL sections on the direct path
and `bsl2-text` (BSL2B) on the text path. Each job builds thirteen test applications (BSLTM1 to BSLTM5 for mathematics and bits, BSLTA1 to
BSLTA7 for arrays, and BSLTHDR, which includes every BSL header together; the compiler's workspace
is about 13,400 words, so the cases are split over small programs), links them with generated
section address tables and runs them; the pass lines carry the case totals counted from the
test sources. Everything is job-private; nothing is installed. Run:
`tools/tests/run-promoted-suite bsl-math-arrays`.

Suite 024 `bsl-sorting-collections` owns two identities, one per job, for BSL.3 (sorting,
searching and collections): `bsl3-direct` (BSL3A) compiles the six BSL sections on the direct
path and `bsl3-text` (BSL3B) on the text path. Each job builds thirteen test applications (six
for sorting and searching, four for the dynamic vector, queue, list and storage failure, two
cross-family programs and one that includes every BSL header together), links them with
generated section address tables and runs them; the pass lines carry the case totals counted
from the test sources. The storage-failure program takes all free storage with GETVEC and then
releases it. Everything is job-private; nothing is installed. Run:
`tools/tests/run-promoted-suite bsl-sorting-collections`.

Suite 025 `bsl-integration` owns five identities, one per job, for BSL.4 (integration and
acceptance): `bsl4-direct` (BSL4A) and `bsl4-text` (BSL4B) compile the six BSL sections on the
direct and the text path and run two workflows that use all six sections together plus the four
examples of the library manual (each prints a block that must equal its `.expected` file);
`bsl4-select-a` (BSL4C) and `bsl4-select-b` (BSL4D) link every one of the 63 non-empty subsets of
the six sections with a program that calls one routine of each linked family; `bsl4-duplicate`
(BSL4E) puts a second exporter of G!338 to G!340 into the table with all six sections, and the run
step must end RC 16 without a pass line. Everything is job-private; nothing is installed. Run:
`tools/tests/run-promoted-suite bsl-integration`.

Suite 026 `native-coroutines` owns six identities (five for NC.2, `nco-qsam-coroutines` added after NCQ round D): `nco-lifecycle` (NCOA) and
`nco-contract` (NCOB, cases 184 to 186 and the manual example) build the accepted coroutine cases with
`CBRCOMP` (`/C/`), the coroutine library, the `NCOGLB` bridge section and a generated section
table, link with `BOOT(BCPLCO)` and run them (each must print exactly its accepted expected lines
once, RC 0); `nco-qsam` (NCOC) builds the `BCPLQSAM` cases 163 and 164 without `BOOT(BCPLCO)` and
without `BOOT(BCPLREG)`; `nco-qsam-coroutines` (NCOF) builds and runs the four programs of
`native-cambridge-compiler/coroutines/tests/qsam/` that use `BCPLQSAM` inside coroutines (NCQ4 ends RC 8 by
design, a job highest RC of 8 is accepted for this job only; unattended batch); `nco-duplicate` (NCOD) adds a second exporter of G!298 and the run step
must end RC 16 without case lines; `nco-inspect` (NCOE) builds cases 187 to 189, which call the
test-only probe CO4PROB (G!301), with a job-private BCPLCO carrying the accepted probe source and a
test-only bridge with a fourth stub. Job-private; nothing is installed. Run:
`tools/tests/run-promoted-suite native-coroutines`.
