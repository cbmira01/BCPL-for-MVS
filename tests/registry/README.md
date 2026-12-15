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
distribution checks added to the five original checks. The registry command
validates this list. It does not run the full DR.5 workflow.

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
pins the public suite order and labels. Adapter manifests and frozen tables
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
Existing manifests and drivers supply tags, supplemental inputs, DD bindings,
return codes, oracle contents and evidence paths.

## Maintenance

Append assignments without renumbering or recycling aliases. Use lists for
multiple sources. Supply a reason for every nonstandard policy. A new shared
unit must identify its adapter and match its engine, profiles and prerequisites.

The migration checks intentionally require exact RTR.0 parity. Never rewrite
the frozen tables or their checksums to accommodate a discrepancy. Investigate
differences before changing coverage. The reusable reader has no dependency
on the migration tables.

Historical scanning covers tracked Markdown, TSV, text, reStructuredText and
log files outside the registry and its migration records. It recognizes fixture
names, explicit numeric case/test/regression references and ranges, known
textual IDs, MR10 aliases and promoted identifiers. Numeric prose follows the
native runner's display convention. It does not infer identities from isolated
numbers such as JOB IDs. The four documented non-case phrases are narrowly
scoped in `registry_history.py`. Review unfamiliar citation formats separately.
