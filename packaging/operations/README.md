# Operations, policies and repository navigation

- [Repository and MVS authority](git-mvs-authority.md) — Git source authority and resident-system verification responsibilities
- [WSL operator command policy](operator-wsl-command-policy.md) — guarded commands, no fail-fast, approvals and reporting
- [Agent workflow status](agent-workflow-status.md) — in-flight agent work, open PRs and next steps
- [Repository map](repository-map.md) — directories, sources, build and test entry points
- [Promoted round tests](promoted-round-tests-20261214.md) — CBR.1 to CBR.8 checks promoted to permanent suites, and the disposition of every round script
- [Runtime development workflow](runtime-development-workflow.md)
- [Runtime object promotion](runtime-object-promotion.md)
- [Maintenance](maintenance/) — historical repository/regression maintenance notes
- [Stage 2A precommit source relocation review](maintenance/repository-module-stage2a-precommit-review-20261103.md) — proposed extension-path move, candidate checks, and verification gates
- [Stage 2A V2/V3 host-check remediation](maintenance/stage2a-v2-v3-host-check-remediation-20261103.md) — failing checks, corrections and 49-deck offline parity gate
- [Stage 2A V1–V3 host verification record](maintenance/stage2a-v1-v3-verification-20261103.md) — owner-reported WSL unit tests, Q5PKG synthetic check, and 49-deck old/new parity
- [Stage 2A V4 verification and completion](maintenance/stage2a-v4-verification-and-completion-20261103.md) — four read-only MVS PDS inventories; 16 successful native cases; bounded Stage 2A completion
- [Stage 2B suite ownership implementation](maintenance/stage2b-manifest-implementation-20261104.md) — 177-case suite manifest design, compatible runner and host-only checks; native parity pending
- [Stage 2B host verification and completion](maintenance/stage2b-host-verification-and-completion-20261104.md) — owner-accepted seven host unit tests, 177-case manifest verification and bounded Stage 2B completion; native parity remains a separate gate
- [Stage 1 repository/module and regression migration audit](maintenance/repository-module-and-regression-migration-stage1-audit-20261103.md) — current source/test layout, path dependencies, target mapping and gated migration plan
- [Regression runner performance analysis (9 November 2026)](maintenance/regression-runner-performance-analysis-20261109.md) — 73m57s passing baseline, measured full-printer scan overhead and representative native timings
- [Guarded JES printer-window trial (10 November 2026)](maintenance/jes-printer-window-opt-in-trial-20261110.md) — opt-in byte-scoped JES reader and activation boundaries
- [JES printer-window six-suite verification (10 November 2026)](maintenance/jes-printer-window-six-suite-verification-20261110.md) — owner-reported 194 PASS / 1 expected SKIP, 9m17s elapsed, new QSAM reader exercised
- [Native-regression printer-window default decision (10 November 2026)](maintenance/jes-printer-window-default-decision-20261110.md) — owner-directed default-on for native cases 00–176, explicit legacy override, no change to generic JES tools
- [QSAM active JCL helper dependency proposal](maintenance/qsam-active-jcl-helper-dependency-proposal-20261109.md) — fixes the 16-DCB probe's archived Q.0 helper path; proposes later extraction of reusable IFOX/IEWL JCL helpers

The canonical [clean-room reconstruction guide](../../docs/Rebuild-BCPL-for-MVS-from-source.md) remains in `docs/`, not here. A Git commit does not authorize JES submissions, dataset writes or production-object promotion.


## Pending repository maintenance

### Review `cambridge-compiler/` after NCC closure and before BSL begins

**Status** — Pending, requested by the owner on 20 December 2026.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

Review the home of ICINT20, ICLIB, historical construction JCL and CBR
fixtures alongside the RSTCOMP build and its Bootstrap toolchain dependencies.
Compare retaining and reorganizing the directory, renaming it (one option
is `interpreted-cambridge-compiler/`), and relocating individual components.
Consider whether to consolidate RSTCOMP construction here. Bring the proposed
layout to the owner before moving anything. Preserve historical inputs.

For the approved layout, update READMEs, repository map, JCL, build and
test paths, manifests and clean-room instructions. Verify clean-room
reconstruction and regression compatibility with separately authorized
target evidence. This task creates no new march or automatic transition.

## Revision notes

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded the deferred directory review.
