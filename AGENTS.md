# AGENTS.md — BCPL for MVS 3.8 Reconstruction

Repository-wide instructions for AI-assisted development, independent of agent vendor or execution environment. This file is an entry point to existing project governance, not a replacement for approved architecture, operating policies, milestone contracts or owner decisions. If a material conflict is found, identify it and seek owner resolution before proceeding with the affected work.

## 1. Project identity and scope

Reconstruct a usable historical Cambridge BCPL programming system for IBM System/370 under MVS 3.8J, using Hercules/TK5 for target verification. Preserve historical evidence and distinguish reconstruction from new functionality. This is a compiler, runtime, library and operating-system integration project.

Keep these environments distinct:
- MR10 Kit Compiler: preserved, independently usable interpreter-hosted bootstrap.
- Bootstrap toolchain: demoted interpreter-hosted Cambridge compiler and CG370 producing native System/370 applications.
- Cambridge Compiler: restoration of the historical compiler, supporting interpreted and ultimately native-running execution.

Do not equate native application generation with native compiler execution or self-compilation. Consult current accepted contracts for the status of each environment. Use the project's established terminology for the Core Runtime, historical Base Library, compiler libraries, System Extensions, Standard Libraries and User/Site Libraries.

## 2. Authoritative reading and session initialization

Start from the current `main` revision, not a remembered commit, stale checkout or another agent's account. Establish the actual repository, branch, HEAD and working-tree status when locally available. A connector-only session should verify the remote revision and disclose the absence of a local checkout.

Read the relevant documents before making changes:

| Entry point | Authority or purpose |
| --- | --- |
| [README.md](README.md) | Project overview and repository organization |
| [Packaging index](packaging/README.md) | Engineering records and authority |
| [Milestone index](packaging/milestones/README.md) | Current milestone and march status |
| [Architecture index](packaging/architecture/README.md) | Approved contracts and design records |
| [Runtime and library nomenclature](packaging/architecture/runtime-and-library-nomenclature.md) | Official terminology |
| [Global Number Registry](packaging/architecture/global-number-registry.md) | Global-vector allocations and ownership |
| [INTCODE X-class Instruction Registry](packaging/architecture/intcode-x-class-instruction-registry.md) | Interpreter instruction allocations |
| [Operations index](packaging/operations/README.md) | Repository and target operating procedures |
| [Git/MVS authority](packaging/operations/git-mvs-authority.md) | Source versus execution authority |
| [WSL operator command policy](packaging/operations/operator-wsl-command-policy.md) | Mandatory command and authorization rules |
| [Clean-room reconstruction](docs/Rebuild-BCPL-for-MVS-from-source.md) | Canonical rebuild procedure |
| [Regression suite contracts](tests/README.md) | Test identities, prerequisites and reporting |
| [Test coordinator](tools/tests/README.md) | Suite execution and operational safety |
| [Dataset manifest](config/dspal.yaml) | Managed development dataset inventory |
| [Distribution manifest](packaging/distribution/manifest/README.md) | Release selection and installation namespaces |

For the active march, read its governing milestone, approved design decisions, opening record, relevant predecessor closures, recent commits and outstanding evidence. Distinguish proposals, approved decisions, accepted results, and historical/archive material. Do not treat an old README or archived procedure as an instruction to repeat an operation.

Briefly establish the current state, approved scope, immediate dependency and next action. Verify previous handoff assertions against GitHub and available evidence. Follow task-specific or subtree instructions where applicable, provided they do not contradict owner-approved project policy.

## 3. Governance and development discipline

- Preserve official milestone and march names, identifiers, sequencing and acceptance criteria.
- Obtain owner approval to open or close a march, establish a milestone, materially change architecture, allocate public global numbers or X-class instructions, or depart from approved scope.
- Do not reopen settled decisions without demonstrated cause. Present significant design alternatives, evidence, tradeoffs and a recommendation before implementation; allow owner discussion.
- Within authorized scope, proceed with focused implementation, review and verification. Do not turn every routine implementation detail into an approval gate.
- Distinguish CLOSED from CLOSED (qualified). Preserve the exact scope, unresolved qualifications and downstream obligations; do not silently convert qualified acceptance into unconditional acceptance.
- Update governing records when decisions or acceptance status change. Preserve historical results and IDs; do not rewrite prior evidence to match later outcomes.
- Keep changes small enough to review and coherent enough to test. Avoid unrelated refactors, speculative functionality and changes to established defaults.

## 4. Historical and technical integrity

- Preserve `richards-bcpltape/` and other historical inputs as evidence. Separate original sources, generated transformations, reconstructed implementation and new extensions. Document provenance and uncertainty.
- Investigate actual historical sources, callers, generated code and applicable target contracts before changing semantics. Prefer a source-grounded reconstruction over an invented interface.
- Consult the registries before assigning globals or INTCODE X-class instructions. Check effective owners, declarations, generated decks and collisions across relevant environments; record approved allocations.
- Preserve ABI, word/byte representation, character encoding boundaries, record geometry, linkage and storage contracts. Verify changes against the appropriate compiler/runtime profile rather than assuming all profiles are interchangeable.
- Keep text conversion distinct from binary object-deck handling. Do not process binary FB80 relocatable objects as ordinary CP037 text.
- Keep accepted bootstrap and production baselines intact while developing isolated candidates. Follow approved build/dependency selection and promotion architecture.
- Respect [LICENSE.md](LICENSE.md), [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and [PUBLIC-RELEASE-AUDIT.md](PUBLIC-RELEASE-AUDIT.md). Do not infer historical redistribution rights from the license of original project work.

## 5. Git and target-system authority

GitHub `main` is authoritative for project sources, JCL, configuration, contracts and acceptance records. Resident MVS is authoritative for observed target build and execution behavior, not a parallel source repository.

- `main` is the sole authoritative development branch. Never rewrite history on `main`; commit and push only with owner authorization.
- Agents that can commit directly to `main` (for example ChatGPT through the GitHub connector) do so with owner authorization and create no feature branches.
- Agents whose platform cannot commit to `main` (for example Claude Code) use a short-lived `claude/<topic>` branch: one task per branch and per pull request, rebased or merged onto current `main` before the PR is opened, and merged promptly by the owner. A branch is a transport for one change, never an independent development track. Open the PR only with owner authorization; the owner merges.
- Before starting, and again before writing, every agent inspects the current remote `main` HEAD, open pull requests and [agent-workflow-status.md](packaging/operations/agent-workflow-status.md) for overlapping work, reconciles any changes made by the other agent, and preserves unrelated changes. Use fast-forward synchronization for an existing local checkout. Never force-push or discard owner changes.
- Do not start work on files that have an open pull request, or a status-record row, from the other agent. Record in-flight work in the status record, not solely in either agent's conversation or memory.
- After a commit or merge, the responsible agent updates the status record, in the same change where practical, with the resulting revision, completed work, verification evidence, outstanding obligations and recommended next action. Evidence the agent checked itself is recorded separately from evidence the owner reports from the target system.
- An agent without access to the owner's WSL/Hercules/MVS bench cannot run anything there. Commands for the operator are drafts that the owner runs; record evidence only from the owner's reported output (section 6).
- After every push, check GitHub Actions for the exact pushed commit. Follow each triggered workflow to completion and report its result with a run link. For failures, inspect the failed job logs and report the failing step, cause if known, and next action. If no workflow was triggered, say so. If verification is blocked or incomplete, report what remains unverified. The `Offline checks` workflow (`.github/workflows/offline-checks.yml`, jobs `fast` and `full`) runs on every pull request and every push to `main`, including direct commits; it is warn only (no required checks), so read its result rather than assuming green, and report or fix a red one. A green result is offline only (section 6) and says nothing about JES, MVS or installed-object results. The pull-request template asks for offline-checked and not-checked items.
- Use meaningful commit messages and review the resulting diff. Report the actual committed SHA and whether it is present on remote `main`. Do not claim a commit or push succeeded without evidence.
- Use the available Git tools or GitHub connector. If repository or execution access is unavailable, disclose the limitation rather than inventing results or requiring unnecessary local agent installation.
- After every operational commit, supply executable WSL update and relevant verification commands per the operator policy. Do not distribute downloadable handoff packages in place of Git.
- A Git write is not authorization for JES submission, MVS dataset changes, device operations, installation or production promotion. Obtain the applicable separate owner authorization.
- Use job-private temporary datasets or approved candidate namespaces; select input/object profiles explicitly. Never silently substitute candidate and installed objects.
- Do not overwrite permanent production objects or datasets without explicit approval. Use manifest-driven dataset tools and the documented binary-safe object transfer/build path. Do not bypass reconstruction or promotion gates.
- Do not commit secrets, machine-local settings, private spool material or incidental generated outputs. Preserve accepted evidence and private release receipts/no-retry markers before any cleanup of `workarea/`.

## 6. Verification and evidence

Perform available independent source review, host-only checks and test preparation yourself. The operator performs work requiring resident WSL/Hercules/MVS access when the agent does not have it. Do not imply access to the operator's filesystem, JES or MVS.

- Use repository-owned tools under `tools/checks/`, `tools/tests/`, `tools/mr10/`, `tools/bootstrap/` and `tools/mvs/` as appropriate. Read their current usage and prerequisites.
- Start with focused, independently specified expected results, including relevant boundary and negative cases. Do not derive the sole expected result from the same implementation being tested.
- Preserve test IDs, suite ownership, profile selection and existing fixture oracles. Add permanent regression coverage for repaired or restored contracts according to the owning march's acceptance plan; document where and how it runs.
- Distinguish offline verification, assembly, linkage, actual application execution and installed-object verification. A successful earlier stage does not prove a later stage.
- Identify every MVS test result by the `main` commit it ran from, the UTC date and time, the suite and test (or job) name, and the evidence folder. MVS job numbers wrap after 10000 and have wrapped several times in this project, so a job number is never an identifier on its own: give it only as an extra, always with its date. Do not rewrite older records that cite a job number alone.
- Record source revision, build inputs/profile, job identity, step return codes, assembler severity, relevant linkage evidence, expected/actual output and test outcome. Preserve diagnostic evidence on failure as well as success.
- Distinguish PASS, FAIL, expected SKIP, BLOCKED, not run and N/A. Honor test-specific expected return codes and output contracts; nonzero application RC can be intentional. Do not suppress a failure or count a rerun as an uninterrupted green campaign.
- Do not rerun accepted expensive panels without cause. Run focused checks first and broader regressions at the gates defined by the governing march/milestone.
- Do not claim historical compatibility, clean-room reproducibility, native compiler operation or release certification beyond the demonstrated scope.

Useful offline discovery commands (verify current usage before execution):

```sh
tools/tests/run-suite --list
tools/tests/run-suite bootstrap --check
```

These are not substitutes for required target tests. For MVS-running commands, follow the approved test profile, device restrictions and explicit operator authorization.

## 7. Operator interaction and command blocks

Follow the [WSL operator command policy](packaging/operations/operator-wsl-command-policy.md) in full.

- Batch and consolidate as many compatible tests as practical per prompt/reply cycle. Avoid needless serial exchanges and duplicate builds. Keep dependent tests gated on their prerequisites; do not bypass approval boundaries to achieve batching.
- Supply copy/paste-ready commands from the repository root; the normal owner checkout is `~/Source/Repos/BCPL-for-MVS`. Prefer existing scripts rather than elaborate inline programs.
- Never enable shell fail-fast in operator-pasted WSL blocks (`set -e`, `set -u`, `set -o pipefail`, or combinations), and never use top-level `exit`. Use explicit return-code reporting and ordinary conditional gates; leave the interactive shell usable.
- Check shell syntax and failure paths before providing command blocks. Do not execute MVS steps merely to validate shell syntax. Report important return codes; preserve job reports on success and failure. Skip dependent operations when prerequisites fail.
- Clearly identify which commands are read-only/offline and which submit jobs, modify datasets or perform other separately authorized operations.
- Communicate concisely: what changed, what was actually verified, what remains unverified, and the next operator action. Do not report an inferred or simulated result as an executed test.

## 8. Continuation and handoff

Keep durable institutional knowledge in Git, not solely in agent-specific memory. Maintain relevant milestone records and receipts as work proceeds.

When handing off a session, provide a portable text prompt with repository and branch, last verified commit, current milestone/march and status, authoritative document paths, approved scope, completed work and evidence, remaining qualifications, exact pending tests or dependencies, and the next action or owner decision. Make clear which operations have and have not been authorized. Do not declare a march closed or open its successor merely because a conversation is ending.

A new agent must independently reconcile the handoff against current `main`. This file should remain stable across milestones; current status belongs in the milestone records, not here.

## 9. Agent authorship marking

All commits are authored under the owner's Git identity, so authorship of AI-assisted work must be marked in the content itself. Do not rewrite existing records or history to add markers.

**Commit messages.** End every commit message that contains agent-written content with a blank line and these trailers (omit none that apply):

    Agent: <product> (<model, if known>)
    Co-Authored-By: <product> <noreply address supplied by the product, if any>

Examples: `Agent: ChatGPT Codex (GPT-5.x)`, `Agent: Claude Code (Claude Sonnet 5.5)`. Purely owner-written commits need no trailer.

**Progress records.** New or substantially revised records under `packaging/milestones/`, `packaging/evidence/` and `packaging/operations/` (openings, closures, kickoffs, evidence summaries, handoffs) carry one header line beside Status:

    **Prepared by** — <product> (<model>), <date>; owner direction/approval recorded below

An agent that edits an existing record adds an entry to a short `Revision notes` list at the foot (`<date> — <product> (<model>): <what changed>`) instead of altering the original line. Records the owner wrote or approved verbatim may say `Prepared by — Owner`.

"Prepared by" states who drafted the text. It is not approval: owner approval, acceptance and closure remain recorded separately under section 3.
