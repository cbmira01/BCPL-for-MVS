# NCC.5 — Integration and acceptance: closure proposal

**Status** — ACCEPTED by owner direction on 24 December 2026 EST; see the [NCC.5 closure](ncc5-closure-20261225.md). (Originally PROPOSED.) Closing NCC.5 is the owner's decision; nothing here closes it, opens a successor, installs or promotes anything.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction ("proceed NCC5", 24 December 2026; D1 to D8 approved) recorded in the [opening record](ncc5-opening-20261224.md)

All bench results below are **owner-reported** from the owner's runs. The agent verified offline only: source, tests, diffs between the
commits named, and the pasted output. Evidence kept in Git: `packaging/evidence/native-cambridge-compiler/bench/` (small text files;
everything else hashed in `manifest.sha256`).

## What the owner would be accepting

An installed native Cambridge compiler (`CAMB_LOAD(CBRCOMP)`) that, with no ICINT20G or RSTCOMP step in the routine jobs, builds its own
runtime library, compiles and runs the three fixture applications on the text and direct paths, rebuilds itself from the maintained
sources with eleven equal object comparisons, and, after one controlled source change in a copy of the BCPL section, produces the
predicted changed message. A clean rebuild from Git restores that compiler and its jobs. A permanent suite (021) covers the cycle.

## Evidence

| Item | Result | Where |
| --- | --- | --- |
| Install (D1) | `CAMB_LOAD(CBRCOMP)` added by `NCCINST` JOB 697; rollback `tools/datasets/dspal rm CAMB_LOAD CBRCOMP`. Seed image committed with owner approval, SHA-256 `dd52dd27…cf2a83` | [round B](ncc5-round-b-20261224.md) |
| Routine cycle, round B (main 4afac3d7) | `NCCRT` JOB 750, `NCCAPP` JOB 752, `NCCREB` JOB 779, `NCCMOD` JOB 781, all judged PASS | `ncc5-round-b-20261224T200635Z` |
| Clean rebuild (main e6bbb7b6) | RC 0 in 8m 49s, Guide Steps 0 to 10; Step 10 restored the compiler: `NCCINST` JOB 894, `NCCRT` JOB 896 | [closing gate](ncc5-closing-gate-20261224.md) |
| Production selection (main 8bcb0640) | PASS with the device cases; the only SKIP is bootstrap 083 | `20261224T213506Z-27614-rl6l2wnu` |
| Promoted 011 to 016 (main 8bcb0640) | PASS: 9, 42, 5, 30, 8 and 17 cases | same run |
| Promoted 017 to 020 (main 955d7cd1) | PASS: 18/18, 13/13, 4/4, 2/2 (date proof 18 of 18 first) | `20261225T012235Z-74944-hqxwktcm` |
| Suite 021 (main f9e00cc0) | PASS 4/4: `NCCRT` JOB 1898, `NCCAPP` 1899, `NCCREB` 1900, `NCCMOD` 1901 | `20261225T025513Z-3890-hraofzrh` |

Registry: 21 suites, 379 owned identities, 388 references.

## Decisions D1 to D8

| ID | Outcome |
| --- | --- |
| D1 additive install | Done as approved. Nothing existing was touched. |
| D2 staging counts as setup | Done: `dspal populate` stages sources and JCL from Git. |
| D3 build JCL in the repo, staged to `CAMB_JCL` | Done, with a **deviation**: the members are four self-contained jobs (`NCCRT`, `NCCAPP`, `NCCREB`, `NCCMOD`, plus the diagnostic `NCCDBG`), not parameterized cataloged procedures (`NCCCOMP`, `NCCLINK`, `NCCRUN`) as the design record first sketched. Direct and text paths are both exercised. |
| D4 no bootstrap in the routine cycle | The generator lints every job body for ICINT19, ICINT20, ICINT20G, RSTCOMP, CAMB_INTCODE and INTCODE; the four job summaries show no such step. The one use of the bootstrap is the seed install (`NCCINST`), which the rebuild's Step 10 repeats. |
| D5 controlled change | A copy of the BCPL section changes `COMPILATION SUCCESSFUL` to `COMPILATION SUCCESSFUL NCC5MOD`; the rebuilt compiler printed the predicted text once and not the original. The unmodified rebuild gave eleven equal object comparisons. |
| D6 closing gate | One clean rebuild and a full regression, each after the owner's own Y. The regression is a **combination of runs** (qualification 1). |
| D7 one permanent suite | Suite 021 `native-build-cycle`, four identities, YAML registry. |
| D8 clean rebuild restores the compiler | Guide Step 10 `tools/reconstruction/restore-native-compiler`, exact inventories enforced; shown by the rebuild above. |

## Qualifications to carry if accepted as CLOSED (qualified)

1. **The closing regression is not one uninterrupted campaign.** After the clean rebuild at e6bbb7b6: the production selection and suites
   011 to 016 passed at 8bcb0640; 017 failed there (qualification 3) and 018 to 021 did not run. 017 to 020 then passed at 955d7cd1, and
   021, which had failed on a decoding fault at its first run (qualification 4), passed at f9e00cc0. Between e6bbb7b6 and f9e00cc0 a `git diff`
   shows changes only under `tools/checks/`, `tools/tests/` and `packaging/`; nothing under `native-cambridge-compiler/`, `core-runtime/`,
   `cambridge-compiler/`, `bootstrap-toolchain/`, `mr10-kit-compiler/`, `config/` or `tests/registry/` changed. The `tools/` changes did alter
   test logic (the coordinator, the suite 017 adapter, the shared report reader), so the later runs are not the same test code as the first.
2. **Not run in the gate:** the two historical MR10 diagnostic suites (`mr10-coroutines`, `mr10-probes`; the latter has the known expected failure)
   were outside the selection, and bootstrap case 083 is a SKIP.
3. **Suite 017 date normalization.** The compiler stamps the job's date into every section, and the assembler stamps its own date (yyddd) into
   the END record, so the digests frozen from JOB 624 hold only for 23 DEC 26. The check now reads the job's own date from its receipt, requires
   exactly one stamp (and, for assembled objects, one END-record date equal to that date), replaces only those, and compares with the unchanged
   `visits-624.json`; it passed 18 of 18 on the failing run's own artifacts before any new job ran. This is a change to the test, not to the
   fixture, and it assumes those two fields are the only date-dependent bytes (the proof supports that for these 18 artifacts).
4. **First suite 021 run failed on the runner**, not the build: the shared reader decoded the NCCRT object dump as strict UTF-8. Fixed with replacement
   decoding (PR 139); the other suites use the same helper and gain the same tolerance.
5. **"MVS-only" is shown for the build cycle, not for submission.** The four jobs ran on MVS with no routine Python, but every submission in
   this march went through the repository's host tools (`dspal submit`, the suite runner). An operator submitting `CAMB_JCL` members from MVS alone
   was not demonstrated.
6. **Seed and bootstrap.** The native compiler in `CAMB_LOAD` descends from the digest-checked JOB 606 interpreted image through `NCCINST`; every
   rebuild repeats that one bootstrap use. The seed image is the only compiler binary committed; other compiler binaries and object decks stay
   out of Git, and redistribution rights remain unresolved (preserve-first, no new grant).
7. **Native `BLIB` against interpreter-built `LIB`.** `NCCLIB` runs the three fixtures, but a byte or behaviour comparison with the interpreter-built
   library was never made.
8. **NCC.1 replay.** The owner decided on 24 December to hash the `ncc1-*` folders and accept their loss; replay means re-running at the revision each
   record names. The evidence manifest is now cumulative so the earlier hashes survive the rebuild.
9. **Carried unchanged from NCC.4:** its nine qualifications, including the link time stamp, text against direct path, three fixtures and large literals.
10. **Not claimed:** release, tape production, distribution, a native-running compiler as the default tool, or any rights position. The
    [milestone](milestone-native-cambridge-compiler.md) stays OPEN.
11. **Unexplained:** an empty `FETCH_HEAD` file dated 20 December sits in the owner's checkout root; the gate did not create it.

## Resolved during the gate

The check moved into `parse_promoted` (`nc3.check_evidence`) had never run on real evidence; it has now run on suites 018 to 021 and passed.

## Owner decision requested

Accept NCC.5 as CLOSED (qualified) with the eleven qualifications above, or name what must change first. If accepted, the closure record,
milestone page and status log are updated by the agent in a separate PR; the successor (BSL, PR 104, proposal only) is not opened by this proposal.

## Revision notes
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): initial proposal.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): status changed to accepted; the closure record carries the decision.
