# RTR.0 — Approved contract and inventory

**Status** — Owner approved the contract and inventory recommendations, 14 December 2026 EST
**Prepared by** — ChatGPT Codex (GPT-6), 14 December 2026. Owner decisions below.

Freeze at main 11754a8c6f34b0d298a829766b56a775647f97f7. The [inventory](rtr0-inventory.tsv) assigns one owner for each of 320 tests. The [selection crosswalk](rtr0-selections.tsv) preserves 329 ordered references. These are design review tables, never runner inputs or a combined acceptance total.

## Decisions and numbering

D1–D4 and D10 stand. The owner accepted D5 dual display until retired, D6 fixtures in place, D7 validate old manifests through parity and decide their future in RTR.4, D9 existing evidence paths. D8 follows the [approved disposition](rtr0-mr10-study.md).

Follow coordinator order. Quote suite 001–999 and local test 0001–9999. Reject zero, duplicates, unknown references and reused aliases. Sort numeric IDs numerically. For textual IDs use frozen manifest order after numeric cases. Append new identities without renumbering. Keep the old spelling including leading zeros. Display new ID and name followed by the legacy ID. Resolve a historical selector plus ID through the crosswalk. The ordinary MR10 runner uses category/name, e.g. data-movement/bytes. Preserve mr10/bytes as a secondary spelling where unambiguous. Never infer aliases by dropping arbitrary prefixes.

| Suite | Owner rows | Existing selection |
| --- | ---: | ---: |
| 001 mr10 | 12 | 12 |
| 002 mr10-coroutines-supported | 5 | 5 |
| 003 mr10-coroutines | 1 | 5 |
| 004 mr10-probes | 6 | 11 |
| 005 bootstrap | 150 | 150 |
| 006 runtime-extensions | 17 | 17 |
| 007 bcpltime | 4 | 4 |
| 008 bcplqsam | 17 | 17 |
| 009 coroutines | 16 | 13 |
| 010 coroutine-contract | 2 | 2 |
| 011 icint20g | 9 | 9 |
| 012 icint20-interp | 42 | 42 |
| 013 native-float | 5 | 5 |
| 014 native-checking | 12 | 12 |
| 015 native-compiler-build | 8 | 8 |
| 016 native-runtime-candidate | 14 | 17 |

Preserve existing name selectors at their original scope. Numeric suite selection means owner rows. Report which selection was used. This preserves scripts but makes two scopes visible. For example, mr10-probes selects the original eleven in order. Suite 004 owns six. Never silently mix scopes. A selector can refer to another suite's test but cannot define it again. Preserve separate runs in different campaign contexts.

## YAML contract

One index with ordered suites, named selections, gate sets and shared units, plus one file per suite for tests. Family is an attribute. Example fragments illustrate the two files.

```yaml
suites:
  - suite_no: "007"
    suite_name: bcpltime
    family: numbered-native
    tests: "007-bcpltime.yaml"
    runner: tools/tests/run-suite
    engine: native
    profiles: [production, installed-r5-t1]
```

```yaml
tests:
  - test_no: "0002"
    test_name: bcpldemo-bcpltime
    legacy_id: "160"
    unit: "160"
    fixture: tests/system-extensions/bcpltime/160-bcpldemo-bcpltime
    requires: [boot-obj, bcx, bcpltime, bcpldemo]
    policy: standard
```

Require suite fields above, test fields above and a reason for nonstandard policy. Allow extra aliases and a unit override of runner, engine, profiles and prerequisites. No profile uses an empty list. Preserve TSV tags, artifact requirements, DDs, step contracts and oracles via the existing adapters. Fixture denotes the primary directory, script or source list. Expand comma-separated sources into YAML lists. Retain all supplemental inputs, including malformed-literal-1 through -5. Reject missing paths, contradictory unit settings and incompatible profile selections before JES.

## Units, gates and evidence

- A unit identifies the invocation needed to produce a verdict. A runner may launch several units together. Report all executed outcomes and identify requested rows. Keep separate verdicts when a job judges several cases. A missing or failed job cannot supply a PASS.
- 001–004 retain panel and probe runners, supported wrapper and exact fail-stop order. 005–009 numbered rows use run-suite and existing native execution. 083 stays SKIP, 175/176 BLOCKED without device authorization. Preserve guarded punch start and registrar logs for 194–197. 010 uses the paired MR10/native drivers with independent oracles.
- 011 has nine verdicts from one installed ICINT20G job. 012 invokes the ICINT20 panel with fixture jobs. 013 and 014 each share a deck within their suite. 015 splits five build verdicts and three object verdicts. Preserve the replay qualification for jobs 8826 and 8827.
- 009-0014 through 0016 keep the promoted run-cbr4-integration invocation shared with five 016 rows. Its switch and overflow run separately inside the probe. They do not inherit the numbered native profile. nr-aptovec-coroutine remains a separate 016 bound check. Retain all existing wrapper invocations until narrower selection has been proven equivalent.
- Families in order are MR10 kit (001–004), numbered native (005–009), coroutine contract (010), interpreter and compiler (011), promoted (012–016). Family selects owners once. Execution uses each unit's adapter.
- Use historical **names** for the following campaigns. Numeric substitution would change the scope.
- Post-rebuild [round C](../../../tools/checks/run-cbr9-round-c) runs mr10, mr10-probes, mr10-coroutines-supported, coroutine-contract, icint20g with RSTCOMP, bootstrap twice (default and ICINT20G/RSTCOMP), runtime-extensions, bcpltime, bcplqsam and coroutines. Use production for numbered native tests. Keep the authorized device rerun separate.
- The [promoted bench](../../../tools/checks/run-promoted-suites-bench) selects icint20g, icint20-interp, native-float, native-checking, native-compiler-build and native-runtime-candidate.
- The [DR.5 offline workflow](../../../.github/workflows/dr5-offline-verification.yml) runs unit-tests, release-tests, coordinator, bootstrap-inputs and debugint. The coordinator calls `tools/tests/run-project-regressions --check` without suite filters. Keep all five host checks.
- The [DR.5 production campaign](../documentation-refactoring/dr5-final-evidence-reconciliation-and-closure-recommendation-20261127.md) covered mr10, mr10-coroutines-supported, bootstrap, runtime-extensions, bcpltime, bcplqsam, coroutines and coroutine-contract. Device authorization applied only to that run.
- Keep workarea/project-regressions and current per-runner evidence including mr10-probes, mr10-supported-coroutines, test-suites, co6-contract-regressions, icint20g-regression and promoted-suites. Keep step RCs, job IDs, output, build inputs, revision, selection, profile and reasons. Preserve PASS, FAIL, SKIP, BLOCKED, NOT_RUN and provisional OBSERVED separately. Never combine suite acceptance counts.

## Verification limits

Offline comparison against the frozen coordinator constants, runner IDs and manifests checked all 16 ordered selections, contiguous owner numbering, unique primary aliases and exclusion of six unverified cases. GitHub path checks covered every primary fixture or driver. For the 201 numbered cases, 196 had expected.txt, case 48 had source.bcpl and 194–197 had matching registrar-native.txt markers. For the compiler source directory, all five input containers (bcpl, syn, trn, cg and blib) were present. Path checks do not establish runtime behavior. Full dependency validation, historical citation resolution and coordinator parity belong to later marches.

## Revision notes

- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner approval of D8, the YAML layout, numbering and selector scopes. Reconciled gate lists and checked fixture paths at the frozen revision.
