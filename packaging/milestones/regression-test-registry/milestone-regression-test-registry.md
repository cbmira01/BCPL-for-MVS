# Milestone Regression Test Registry

**Status** — CLOSED without qualification on 16 December 2026 EST. Opened 14 December 2026 EST. [RTR.0 — Contract and inventory](rtr0-closure-20261214.md) CLOSED by owner direction. [RTR.1 — Registry and validator](rtr1-closure-20261214.md) CLOSED without qualification. [RTR.2 — Registry-driven coordinator](rtr2-closure-20261215.md) **CLOSED** without qualification on 15 December 2026 EST. [RTR.3 — Bench parity round](rtr3-closure-20261216.md) **CLOSED** without qualification on 16 December 2026 EST. [RTR.4 — Documentation and acceptance](rtr4-closure-20261216.md) **CLOSED** without qualification by owner direction on 16 December 2026 EST.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-14; drafted at the owner's request after a guided audit of the regression panel and a discussion with the owner on 14 December 2026. The structure in "Owner's structure" is the owner's proposal; the owner's decisions of that date are recorded below.

**Basis** — [Regression suite separation note](../../architecture/regression-suite-separation-20261103.md) (its staged proposal, "retain existing IDs", is superseded for numbering by the owner's decision below); [suite contracts](../../../tests/README.md); [test coordinator](../../../tools/tests/README.md); [promoted round tests record](../../operations/promoted-round-tests-20261214.md).

## Approved RTR.0 baseline

The [opening](rtr0-opening-20261214.md), [contract](rtr0-contract.md), [inventory](rtr0-inventory.tsv), [selection crosswalk](rtr0-selections.tsv) and [MR10 study](rtr0-mr10-study.md) govern the migration. They supersede preliminary estimates and recommendations below. The owner settled D1–D10. Under [approved D7](rtr4-opening-20261216.md), YAML owns active inventory. The MR10 panel export and development recipes remain. See the [acceptance matrix](rtr4-acceptance-20261216.md). D8 preserves the original fixed-stack FAIL and recognizes the anticipated campaign outcome separately.

## Objective

Give every regression test one stable identity in one registry, and make the coordinator read that registry, so that adding a suite (for example for the Native Cambridge Compiler and BSL milestones) is a registry entry and an adapter choice, not a new manifest shape, a new evidence folder and edits in several places in the coordinator.

## Why (audit findings, main `696c7be`)

- About 15 suites in five families are run through four runners and five manifest shapes. The coordinator `tools/tests/run-project-regressions` has a hard-coded suite list and a separate log parser for each suite family.
- Case IDs are two-digit for 00 to 52 and three-digit from 053. Cases 190 to 193 were appended to bootstrap, and 194 to 200 were appended into other suites, so suite membership is scattered over the ID range.
- Special treatment is carried by case number in code: 083 (expected SKIP), 175 and 176 (device opt-in), 194 to 197 (registrar log directory). The known `mr10-probes` failure is carried in records only.
- The `profiles` column is `production,installed-r5-t1` on every numbered row, while `--profile` is required for five suites and rejected for ten.
- The promoted suites list their case IDs twice (manifest and a dictionary in the runner), offer no per-case selection (one MVS job judges many cases), and use a free-text `check` column that nothing reads.
- Evidence goes to eight different `workarea/` locations in two formats.
- The numbered IDs are cited in 161 files, 119 of them under `packaging/`.

What works and is kept: per-suite counts with no combined acceptance total, fixture-as-contract (`expected.txt`, GO return code), host-only `--check` and `--list` before any JES, the separate authorizations for `--run`, `--allow-device` and the guarded punch start, evidence retention on failure, and independent oracles.

## Owner's structure and decisions (14 December 2026)

1. Every test belongs to exactly one suite.
2. Suites are numbered **001 to 999** and have a **suite name** (the names already in use).
3. Within a suite, each test has a number **0001 to 9999** and a **test name** (as now).
4. Suite numbers with names, and test numbers with names, are kept in a **registry**.
5. Existing tests are **migrated** to the new structure: **renumbered from 0001 with permanent aliases** for the old identities.
6. **160 and 161** (and, by the same rule, the `nr-coroutine-*` tests) go in the **suite they exercise**.
7. The registry has a **`unit` column**.
8. **NCC.0 waits for RTR.2** (D2).
9. **`family` stays an attribute**, not a level (D4).
10. The registry is **YAML**, as a standing preference (D10).

**Structure above the suite level:** none as a numbered level (owner decision D4, 14 December 2026): a `family` attribute in the registry (MR10 kit, numbered native, coroutine contract, interpreter and compiler, promoted), plus named gate sets (for example the DR.5 CI set, the post-rebuild round C set) as lists of suites. Reason: families overlap with engine, profile class and milestone as selection keys, a numbered or nested level would force one placement and re-create ranges that encode meaning (the cause of today's scatter), and there are about 15 suites. Revisit if the suite count passes about 50.

## Proposed registry content

One entry per suite and one entry per test, in repository-tracked **YAML** files with a validator. YAML is the owner's standing preference for registry and configuration data. The existing tab-separated suite manifests stay in place and are validated against the registry until their fate is decided (D7).

| Field | Meaning |
| --- | --- |
| `suite_no`, `suite_name` | 001 to 999 and the suite name |
| `family` | MR10 kit, numbered native, coroutine contract, interpreter and compiler, promoted (an attribute, not a level) |
| `test_no`, `test_name` | 0001 to 9999 within the suite, and the test name |
| `legacy_id` | The old identity, kept permanently: `175`, `mr10/bytes`, `ii-stop-one`, `co6-pair`. Never reused. |
| `unit` | The single run that produces this test's verdict. For a numbered native test it is the test itself (one MVS job). For a promoted suite it is the job that judges many tests, so selecting one test runs its whole unit and a failing unit reports all its tests together. |
| `runner` / adapter | Which existing runner executes the unit (`run-regression` per case, `run-regression-panel`, `run-promoted-suite`, `run-icint20g-regression`, `run-co6-*`); existing runners are retained as adapters |
| `engine` | Where it runs: native on MVS, ICINT19, ICINT20G, or host-only |
| `profile class` | `production` / `installed-r5-t1` where the suite takes one, otherwise none |
| `policy` | `standard`, `skip` (083), `device-opt-in` (175, 176), `expected-fail` (the known `mr10-probes` failure), with the reason recorded |
| `fixture` | Path of the existing fixture directory or script; **not moved** |

Display form of an identity: `<suite_no>-<test_no> <test_name>`, with the legacy identity shown beside it in reports until the owner retires that.

## Scope

- Registry format, validator and the one-time assignment of new identities to every existing test, from an inventory frozen at the opening revision.
- Permanent alias table and a check that every legacy identity cited in tracked records resolves to exactly one registry row.
- Coordinator reads the registry for the suite and test lists, selection (`--suite`, `--test`, `--family`), policy (replacing the hard-coded 083, 175, 176 and 194 to 197 special cases) and reporting. Existing runners and verdict logic stay as adapters.
- Placement of cross-package tests in the suite they exercise (160 and 161 are already in BCPLTIME; the `nr-coroutine-*` tests move to the coroutine suite while keeping their promoted `unit`).
- Documentation of the new contract and a rule that new suites are registered, not hard-coded.
- Parity evidence: registry listing versus today's listing (host-only), and one batched bench round of the full regression compared to a recorded baseline.

## Exclusions

Directory or fixture moves; changes to fixtures, expected outputs, oracles or return-code contracts; rewriting any accepted evidence, closure record or historical case citation; a combined acceptance total; a single new runner or evidence format (the full-redesign option, not recommended); new tests beyond what the migration needs; any MVS installation, promotion or dataset change.

## Sequencing

**Before NCC.0** (owner decision D2, 14 December 2026): NCC.0 waits for RTR.2, so the Native Cambridge Compiler and BSL suites are registered from the start. Nothing here changes the Native Cambridge Compiler or BSL scope.

## Proposed marches

| March | Scope | Exit gate |
| --- | --- | --- |
| **RTR.0 — Contract and inventory** | Registry schema and file format, identity assignment rule, alias rules, family and gate-set lists, `unit` semantics, per-test suite placement (including 160/161 and `nr-coroutine-*`), inventory of every test with proposed new and legacy identities, a **closer study of the MR10 probes** (see D8) and the resulting treatment of the accepted, failing and six unverified probes | Approved contract and inventory; owner decisions D5 to D9 settled |
| **RTR.1 — Registry and validator** | Registry files; host-only validator; alias-resolution check over tracked records; parity check that the registry reproduces every current suite listing and count | Offline parity at the same revision; unit tests pass; no MVS |
| **RTR.2 — Registry-driven coordinator** | Coordinator reads the registry; policy columns replace hard-coded cases; new selectors; legacy identities shown beside new ones; old manifests retained until parity is accepted | Host-only equivalence of `--list` and `--check`; focused unit tests |
| **RTR.3 — Bench parity round** | One consolidated operator script runs the registry-driven coordinator over all suites against the recorded pre-change baseline | Owner-reported results equal the baseline (expected SKIP, BLOCKED and known-FAIL cases unchanged); failures preserved |
| **RTR.4 — Documentation and acceptance** | Update `tests/README.md`, `tools/tests/README.md`, CI gates and the status record; decide the fate of the old manifests; onboarding rule for new suites | Owner acceptance; qualifications recorded |

March count and order are proposals; RTR.0 may split or merge them with owner approval. The checks in RTR.1 and RTR.2 are offline and need no authorization beyond ordinary Git review; only RTR.3 submits JES jobs and needs separate owner authorization.

## Dependencies and risks

| Item | State or handling |
| --- | --- |
| Current suites and runners | Kept as adapters; unchanged behavior is the parity requirement |
| Citation of legacy identities | 161 files; protected by permanent aliases and the RTR.1 resolution check, not by rewriting records |
| Operating mode | The owner runs the bench by hand from pasted commands; the plan has one bench round and keeps all other checks host-only |
| Open PRs and status-record rows on `tests/` or `tools/tests/` | Check before each march; none known at this proposal |
| Documentation drift between old and new identities | RTR.4 sweep and the alias check in CI |
| Overlapping coverage (coroutines in five places; compiler behavior in three) | Recorded, not deduplicated; any removal of a test is a separate owner decision |

## Acceptance and verification plan

- Identity and policy changes are verified offline against an independent inventory taken from the repository before the change, not derived from the registry under test.
- The bench round compares per-test outcomes, not only counts, with PASS, FAIL, SKIP, BLOCKED, NOT_RUN and expected-fail kept distinct. Expected return codes and device opt-in rules are honored.
- Source revision, build inputs and job identity are recorded; owner-reported bench evidence is kept separate from agent-checked evidence.
- No claim of historical compatibility or release certification is made.

## Original decision table at proposal time

Settled on 14 December 2026: one suite per test; suites 001 to 999 and tests 0001 to 9999 with names; registry; renumber from 0001 with permanent aliases; 160/161 and `nr-coroutine-*` in the suite they exercise; keep the `unit` column; write this proposal; **D2** NCC.0 waits for RTR.2; **D4** `family` is an attribute; **D10** YAML, always; **D3** plain order. **D8** is deferred to a study task in RTR.0.

| ID | Decision | Recommendation |
| --- | --- | --- |
| D1 | **Name and prefix:** "Regression Test Registry", marches `RTR.n`, directory `packaging/milestones/regression-test-registry/`. | Accept, or give names. |
| D2 | **Sequencing:** **SETTLED** — NCC.0 waits for RTR.2. | — |
| D3 | **Assignment of numbers:** **SETTLED** (14 December 2026, plain order) — suite numbers follow the current coordinator listing order, new suites take the next free number, and no meaning is encoded in ranges; test numbers in each suite follow ascending legacy order, consecutive from 0001. The full table is produced in RTR.0. | — |
| D4 | **Above the suite level:** **SETTLED** — `family` attribute and named gate sets, no numbered level; revisit past about 50 suites. | — |
| D5 | **Display of identities:** new identity first with the legacy identity beside it in reports and evidence; how long the legacy form stays displayed. | Show both until you retire the legacy display; aliases stay permanently. |
| D6 | **Fixture directories:** remain where they are, referenced by the `fixture` field; any later move is a separate decision. | Defer moves. |
| D7 | **Old manifests:** retained and validated against the registry until parity is accepted, then retired or generated from the registry. | Decide in RTR.4. |
| D8 | **MR10 probes and `expected-fail` policy:** **DEFERRED** — the owner wants the MR10 probes studied more closely before deciding. RTR.0 includes that study (what each accepted, failing and unverified probe protects, how the known `mr10-probes` failure arose, and whether it is an `expected-fail`, a fix, or a retirement) and brings the result back as a decision. | Decide in RTR.0 after the study. |
| D9 | **Evidence location:** keep the existing `workarea/` locations during this milestone, or begin converging them. | Keep; convergence is a later decision. |
| D10 | **Registry file format:** **SETTLED** — YAML, always (standing preference). | — |

## Revision notes

- 2026-12-14 — Claude Code (Claude Sonnet 5.5): initial proposal.
- 2026-12-14 — Claude Code (Claude Sonnet 5.5): recorded owner decisions D2, D4, D10 (settled) and D8 (study in RTR.0); YAML registry; D3 left open.
- 2026-12-14 — Claude Code (Claude Sonnet 5.5): recorded owner decision D3 (plain order).
- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner approval of Regression Test Registry and closure of RTR.0.

- 2026-12-14 — ChatGPT Codex (GPT-6) recorded the RTR.1 opening.
- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner closure of RTR.1.
- 2026-12-15 — ChatGPT Codex (GPT-6) recorded the RTR.2 opening and approved approach.
- 2026-12-15 — ChatGPT Codex (GPT-6) recorded owner closure of RTR.2 without qualification.
- 2026-12-16 — ChatGPT Codex (GPT-6) recorded the RTR.4 opening. Owner approved D7 and inventory growth. See the [acceptance matrix](rtr4-acceptance-20261216.md).

- 2026-12-16 — ChatGPT Codex (GPT-6) recorded owner acceptance and closure of RTR.4 and RTR.
