# RTR.1 — Registry and validator — Offline verification

**Status** — OPEN. Registry checks pass. One existing DR.5 gate fails.

**Prepared by** — ChatGPT Codex (GPT-6), 14 December 2026. Owner direction recorded below.

The owner approved implementation and publication on main. Agent evidence
covers the RTR.1 working tree based on e7229df8ff33235f6525807c10fd92199eaa1fe9.
No owner bench results, JES submissions, MVS changes or closure are implied.
PyYAML 6.0.3 was available. Existing distribution manifest tools already require PyYAML.

## Registry checks

Run from the same checkout using the [registry instructions](../../../tests/registry/README.md).
The command `tools/tests/check-registry` returned RC 0. Both SHA-256 values in
the [closure](rtr0-closure-20261214.md) matched. The validator checked 320 owner
rows and 329 references against the independent freeze at
11754a8c6f34b0d298a829766b56a775647f97f7. Each ordered legacy ID list
agreed with the unchanged coordinator's inventory and adapter preflights.
The six unverified probes remained outside the registry.

| Suite | Owned | Named selection | Ordered differences |
| --- | ---: | ---: | ---: |
| 001 mr10 | 12 | 12 | 0 |
| 002 mr10-coroutines-supported | 5 | 5 | 0 |
| 003 mr10-coroutines | 1 | 5 | 0 |
| 004 mr10-probes | 6 | 11 | 0 |
| 005 bootstrap | 150 | 150 | 0 |
| 006 runtime-extensions | 17 | 17 | 0 |
| 007 bcpltime | 4 | 4 | 0 |
| 008 bcplqsam | 17 | 17 | 0 |
| 009 coroutines | 16 | 13 | 0 |
| 010 coroutine-contract | 2 | 2 | 0 |
| 011 icint20g | 9 | 9 | 0 |
| 012 icint20-interp | 42 | 42 | 0 |
| 013 native-float | 5 | 5 | 0 |
| 014 native-checking | 12 | 12 | 0 |
| 015 native-compiler-build | 8 | 8 | 0 |
| 016 native-runtime-candidate | 14 | 17 | 0 |

These counts are inventory only. The original MR10 diagnostic retains its FAIL.
The native-compiler-build evidence remains a replay of jobs 8826 and 8827.

The history check resolved 11,216 distinct line/alias pairs in 449 tracked files
with no unresolved matches. It expands numeric ranges. Its scope differs from
the original numbered-ID audit. The [scanner](../../../tools/tests/registry_history.py)
lists four explicit exceptions for non-case statements. Free-form prose without
recognizable citation syntax still requires human review.

The focused command `python3 -B -m unittest discover -s tools/checks -p 'test_registry.py' -v`
passed all 14 tests. These include adapter and prerequisite drift, malformed YAML,
duplicate keys and aliases, changed selections, shared unit conflicts, missing
fixtures, policy changes, citation parsing and live coordinator comparison.

## Existing host gates

Executed the shell gate commands from the [DR.5 workflow](../../../.github/workflows/dr5-offline-verification.yml)
locally with its temporary directory and Python bytecode settings.

| Gate | Evidence | RC |
| --- | --- | ---: |
| unit-tests | 982 passed including the 14 registry tests | 0 |
| release-tests | 38 passed | 0 |
| manifest-tests | 393 passed | 0 |
| compiler-source-tests | 162 passed | 0 |
| create-tape-tests | 218 passed | 0 |
| install-from-tape-tests | 2 passed | 0 |
| coordinator | All existing suite preflights passed | 0 |
| bootstrap-inputs | Existing input check passed | 0 |
| debugint | BCPLMAIN differs from approved two-card correction | 1 |

## Outstanding work

The DR.5 workflow remains red. The command
`python3 -B tools/checks/run-dr5-debugint-verification.py --check` also failed in a
separate clean checkout of e7229df8. It compares the entire current BCPLMAIN
with 0fde1b7c plus the DR.5 correction. Commit cedf8dd4 applied that fix.
Commit e2b3a0a9 subsequently adopted CBR.7 counting and checked entry in the
same source. This whole-file comparison cannot establish a DEBUGINT regression.
Preserve the failure and review the historical verification scope separately.
No source or gate was changed to obtain a pass.

Recheck the published revision and update the shared milestone index after
resolving the other agent's recorded index reservations. Closure requires owner
acceptance. Leave coordinator integration to RTR.2 and target verification to RTR.3.
