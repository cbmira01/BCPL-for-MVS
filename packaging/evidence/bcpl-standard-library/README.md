# BCPL Standard Library bench evidence (owner-reported)

**Status** — Evidence summary. Every row is a result the owner reported from the bench; the agent did not see the raw
reports (they sit untracked in the owner's `workarea/`). The closure records quoted in the last column hold the full
statements and qualifications.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; BSL.4 rule I6 (owner confirmation of 26 December 2026)

## Summary of the bench runs, BSL.0 to BSL.3

| March | Round A (job-private builds) | Round B and regressions | History kept | Record |
| --- | --- | --- | --- | --- |
| BSL.0 | BSL0A JOB 1906 (26 steps, all RC 0); BSL0B JOB 1907 (duplicate export, run step RC 16 as intended); main 97c2cf3f | none (spike only) | | [bsl0-closure-proposal-20261225.md](../../milestones/bcpl-standard-library/bsl0-closure-proposal-20261225.md) |
| BSL.1 | BSL1A JOB 1919 (21 steps) and BSL1B JOB 1920 (23 steps), all RC 0000; main 94f6c67d | suite 022 2/2 PASS at main 87a0fff7; production 219 PASS, 1 expected SKIP (083), 0 FAIL | JOB 1915 built and ran clean but the judge mislabelled a segment (PR 152) | [bsl1-closure-proposal-20261225.md](../../milestones/bcpl-standard-library/bsl1-closure-proposal-20261225.md) |
| BSL.2 | BSL2A JOB 2368 (91 steps) and BSL2B JOB 2369 (95 steps), all RC 0000; main fc48d817 | suite 023 2/2; suites 011 to 022 154/154; production 219 PASS, 1 SKIP (083), 0 FAIL with device cases | JOB 2364 (main 14c6fe0a) failed with compiler error 145 "Region too small" on the 283-case math program; tests split (PR 158) | [bsl2-closure-proposal-20261226.md](../../milestones/bcpl-standard-library/bsl2-closure-proposal-20261226.md) |
| BSL.3 | BSL3A JOB 2967 (95 steps) and BSL3B JOB 2968 (101 steps), all RC 0000; main 80759353 | suite 024 2/2; suites 011 to 023 156/156 (32 min 30 s); production 219 PASS, 1 SKIP (083), 0 FAIL with device cases 175 and 176 (18 min 37 s) | JOB 2963 (main 5e025ba4) ABENDed S0C4 in a test helper that overran its vector; fixed (PR 163) | [bsl3-closure-proposal-20261226.md](../../milestones/bcpl-standard-library/bsl3-closure-proposal-20261226.md) |

## BSL.4 round A (owner-reported, 26 December 2026)

Run at main 99c01e94 with `tools/checks/run-bsl4-round-a`; offline checks RC 0 (108 tests OK), build RC 0. All five jobs PASS:
BSL4A JOB 3564 (53 steps), BSL4B JOB 3565 (59), BSL4C JOB 3566 (203, subsets 01 to 31), BSL4D JOB 3567 (209, subsets 32 to 63),
every step RC 0000; BSL4E JOB 3568 (23 steps) with only the run step RD at RC 0016, as intended, and no pass line.
Largest test sections: BSLTI1 tree 4150 words and BSLTI2 tree 4127 (of 13448). Raw reports sit in the owner's
`workarea/bsl4-build-p9dhb5k5` and `workarea/bsl4-round-a-20261226T174848Z` (untracked; the agent saw the pasted summary only).
The first full pass of round A: no earlier BSL.4 run exists.

No BSL object was installed or promoted in any march. The BSL.4 round A and closing gate append their own sections below
when the owner reports them.

## BSL.4 closing gate (owner-reported, 26 to 27 December 2026)

Run with `tools/checks/run-bsl4-closing-gate` at main 8e318f36 (logs `mvs-state/bsl4-closing-gate/20261226T195225Z`).
The regression result is a **combination of two runs**, not one uninterrupted campaign.

| Stage | Result |
| --- | --- |
| Suite 025 before the rebuild | 5 of 5 PASS |
| Evidence kept to Git | RC 0; branch `claude/bsl4-bench-evidence-20261226T195406` (PR 168, merged) |
| Clean rebuild from Git (`--unattended --batch-populate`) | RC 0, 19 min 42 s, native compiler restored |
| Production, run 1 | `mr10` 12/12; `mr10-coroutines-supported` 5/5; `bootstrap` 149 PASS, 1 expected SKIP (083); `runtime-extensions` 16 of 17: **case 194 FAIL** |
| Suites 011 to 025 | all PASS, summary RC 0 |
| Production, run 2 (same revision, no rebuild, no pull) | `runtime-extensions` 17/17 (194 included), `bcpltime` 4/4, `bcplqsam` 17/17 (175 and 176 included), `coroutines` 13/13, `coroutine-contract` 2/2; 10 min 46 s; summary `workarea/project-regressions/20261227T003012Z-89217-tspgk076/summary.json` |

Case 194 in run 1 was not an assertion failure. Its `idle.log` shows `jes-idle` returning RC 2 (UNKNOWN: a TK5
`$HASP000 NO ACTIVE JOBS` reply accompanied by four unrecognized console lines), so the check refused to submit and
`result.json` says `idle.log: RC=2`. The job was never submitted and no assertion ran. The log keeps only the `$HASP` line,
so the four lines are not known. Run 1 stopped at the first failing suite, so `bcpltime`, `bcplqsam`, `coroutines` and
`coroutine-contract` did not run until run 2. Run 2's `summary.json` records `git_head` 85afaad3, which is 8e318f36 plus the merge of PR 168; that merge
changed only files under `packaging/evidence/bcpl-standard-library/bench/` (checked with `git diff --name-only 8e318f3 85afaad`),
so no source, JCL or configuration differed between run 1 and run 2.
The post-gate keep run (branch `claude/bsl4-bench-evidence-20261227T010605`) added the kept files of five run folders
(74 small files; 2198 hashed only). Every path in the earlier manifest is still present. For 653 paths the
hash differs from the earlier row (646 under `native-regression/`, plus `cbr9-restored-rebuild` and `co5-production`
files), because the clean rebuild and the rerun regenerated those files; the earlier hashes for them are in Git history
(PR 168). The first production `summary.json` (`project-regressions/20261226T230014Z-42286-d7kpzc2e`) is in the manifest, hashed only.

## What the closing gate keeps

`tools/checks/run-bsl4-keep-evidence` copies small text files (job summaries, submit logs, revision stamps) of the
`workarea/bsl*` run folders into `packaging/evidence/bcpl-standard-library/bench/` and writes `manifest.sha256`
there (SHA-256 and size of every file in those folders and of every other top-level `workarea/` entry), before the clean
rebuild deletes `workarea/`. The first run is in PR 168; a second run after the gate adds the post-rebuild summaries.

## Revision notes

- 2026-12-26 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-26 — Claude Code (Claude Sonnet 5.5): added the BSL.4 round A results.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): added the BSL.4 closing gate results (combined runs, case 194 cause).
