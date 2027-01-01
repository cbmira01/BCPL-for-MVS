# Automatic Checks milestone — definition (not open)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: work up proposals for automatic checks as a milestone of its own, and do not start it (31 December 2026 23:30Z)

**Status** — **DEFINED, NOT OPEN.** A definition and proposal only. No workflow file, branch rule or GitHub setting has been changed. Opening the milestone, and each choice below, needs the owner's separate yes. Source and GitHub Actions history read at `main` 22c50b1 (read-only API calls and one offline run of the gates in a scratch checkout, since removed).

## Goal

Catch a faulty change before it reaches `main` where that is possible offline, say plainly what can never be checked without MVS, and make a red check mean something.

## What runs today (checked)

| Item | Fact |
| --- | --- |
| Workflows | Two files in `.github/workflows/`: `dr5-offline-verification.yml` and `cbr0-dependency-audit.yml`. |
| Triggers | Both: manual (`workflow_dispatch`) and `push` to `main` with **path filters**. **Neither runs on a pull request.** The audit runs only when its own script changes. |
| DR.5 gates | Ten gates: unit tests in `tools/checks` (1642 tests), four packaging test sets, `check-registry`, `run-project-regressions --check`, `prepare-bootstrap --check-inputs`, the DEBUGINT check. 10-minute limit per gate, 35 for the job. |
| Duration | Run on `9ac0270`: 6 min 3 s on GitHub's runner. Offline here, the unit gate took 330 s and `check-registry` 25 s (four cores; a different machine). |
| History | 31 runs of DR.5 since 27 November: **9 passed, 22 failed.** Red is the usual result. |
| Today | `check-registry` **fails on current `main`**: it reports unresolved references to cases 201 and 202 in `docs/product/How-to-Run-BCPL-in-Other-MVS-Modes.md` and the EM.3 record, and one reference to `402` in a REL.3 record. Whether the registry or the documents is wrong is a **question**. |
| Branch rules | `main` has branch protection with no required status checks and no required pull-request reviews (read via the API). The repository has Issues and Discussions turned on, no pull-request template. |

## The case of 31 December (PR 241 and PR 242)

PR 241 merged cases 201 and 202 without the `CASE_ROOTS` entry in `tools/bootstrap/run-regression`, so the numbered native run stopped (runner RC 65) until PR 242.

Would the checks that existed then have caught it? **Partly, and not by name.**

- The DR.5 workflow did run on the PR 241 merge (`9ac0270`) and **failed**, at the registry gate, on unresolved references to 201 and 202 in documents. That is a related symptom, not a check of the runner table. With 22 failures in 31 runs, a red run carried little signal, and the failure came after the merge.
- **No gate compared the runner's case table with the cases in `tests/`.** The test that does (`test_regression_runner_owners.py`) arrived with PR 242.
- The PR 242 fix itself **did not trigger any workflow**: its changed files (`tools/bootstrap/run-regression`, the new test) match none of the path filters, so the fix was never verified by Actions.
- Nothing on a pull request ran at all.

## Proposal

### What should run on each pull request (offline, no MVS)

| Group | Contents | Cost (estimate) |
| --- | --- | --- |
| Fast | `check-registry`, `run-project-regressions --check`, `run-suite --check`, `prepare-bootstrap --check-inputs`, documentation link and registry-reference checks (`check_docs.py`), shell and YAML syntax of changed files | about 1 minute **[unmeasured on the runner]** |
| Full | The ten DR.5 gates as they are, including the unit tests | about 6 minutes (measured) |
| Case-table check | The PR 242 test, which keeps the runner's case table and the `tests/` directories in step | inside the unit gate |

### Can never run on a pull request

Anything that needs Hercules or MVS: JES job submission, `run-suite --run`, native regression panels, assembly with IFOX, linkage with IEWL, tape builds and installs, installed-object checks. A green check says nothing about their verdicts (AGENTS.md section 6). The PR template should say so.

### Options

| Option | What | For | Against |
| --- | --- | --- | --- |
| A | Add `pull_request` to the existing workflow, no other change. | Small. | Red on arrival (registry gate fails now); path filter still skips fixes like PR 242. |
| B | **Fast and Full split.** Fast on every pull request and every push to `main` without path filter; Full on pull requests and push, with filters removed or widened to `tools/**`, `tests/**`, `docs/**`, `packaging/**`. Add the case-table check and the repository-reference check. | Early signal, no skipped fixes. | About 6 minutes per Full run; more Actions minutes (free for a public repository **[unverified]**). |
| C | B plus a scheduled run (daily) to catch drift. | Finds rot. | One more failure channel to watch. |

**Recommendation: B first, C later if wanted.** Before turning anything on, make the existing gates green on `main` (resolve the registry references) so that red means something. An agent can prepare the fix; the owner decides what the registry should say.

### Block or warn (the owner's choice)

| Choice | Effect |
| --- | --- |
| Warn only (no required checks) | Same as today, but visible on the pull request. A merge is never blocked. |
| Required check on pull requests | The owner cannot merge a red pull request without bypassing. Needs a branch rule (the owner changes it; no agent does). |

**Recommendation: warn first**, require the Fast group once `main` has been green for a stretch, and require Full later if it proves stable. A required check does not help a direct commit to `main` by ChatGPT/Codex through the connector: it uses the owner's identity and rights, and whether it can bypass a rule is a **question**. For direct commits the useful part is the push-to-`main` run without path filters and a visible failure afterwards; the check cannot stop them before the fact.

## Questions for the owner

| Q | Question |
| --- | --- |
| Q1 | Option A, B or C? |
| Q2 | Warn, or require the Fast group once green? |
| Q3 | Is the registry or the document right about cases 201, 202 and `402`? |
| Q4 | Should Codex's direct commits go through pull requests when checks exist? (Today AGENTS.md section 5 lets it commit to `main`.) |
| Q5 | Is a scheduled run wanted? |

## Marches (proposed)

| March | Content | Needs |
| --- | --- | --- |
| AC.0 | Offline: make the gates green (registry references), measure the Fast group, draft the workflow and a pull-request template; no setting changed. | Owner opens the milestone. |
| AC.1 | Pull request that adds the workflow; its own checks run on it. | Owner merges. |
| AC.2 | Observation: a stretch of pull requests; fix false alarms; decide required or warn. | Owner's decision. |
| AC.3 | Closure with the AGENTS.md section 5 note if the rule for direct commits changes. | Owner's closure. |

## Rules (proposed)

| ID | Rule |
| --- | --- |
| A1 | Offline checks only; no MVS, JES or Hercules in a workflow. |
| A2 | A check never skips, disables or quarantines a test to go green. |
| A3 | A branch rule or repository setting is changed by the owner only. |
| A4 | Workflow action versions stay pinned by commit, as today. |
| A5 | A green offline check is reported as offline only. |

## Out of scope

Running MVS tests in CI, release builds, and any change to AGENTS.md without the owner's approval.

## Owner approval

None yet; the milestone is **not open**.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): definition written; milestone not open.
