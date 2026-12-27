# BSL.4 — Closure proposal (integration and acceptance; closes the BSL milestone)

**Status** — **CLOSED (qualified) by the owner, 27 December 2026** (card answer "Close BSL.4 (qualified)" to the proposal below). The qualifications below stand. This closes the BCPL Standard Library milestone (qualified); the release milestone is not opened and needs a separate owner decision.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction in the [BSL.4 opening record](bsl4-opening-20261226.md) (rules I1 to I10 confirmed by the owner)

## What was delivered

- Suite **025 bsl-integration** (5 identities, one job each): workflows and examples on the direct and text paths (`BSLTI1`, 35 cases; `BSLTI2`, 29 cases); all 63 selective-link subsets of the six sections, split over two jobs; the duplicate-export job whose run step ends RC 16 with no pass line.
- Library manual [docs/Guide-to-the-BCPL-Standard-Library.md](../../../docs/Guide-to-the-BCPL-Standard-Library.md): a reference row for each of the 73 routines, four worked examples (`ex1` to `ex4`) with expected output, and a worked section-table procedure. `tools/checks/check_bsl_consistency.py` checks it against the headers, modules and example files.
- `run-bsl4-build`, `run-bsl4-round-a`, `run-bsl4-keep-evidence`, `run-bsl4-closing-gate`; offline tests.
- [Distribution proposal](bsl4-distribution-proposal-20261226.md): proposal only (recommended option B, a `bsl` manifest group).
- [Evidence summaries](../../evidence/bcpl-standard-library/README.md) for BSL.0 to BSL.4 and the small bench text files with a hash manifest (PR 168).

## Evidence (owner-reported; the agent saw pasted output, not raw reports)

| Gate | Result |
| --- | --- |
| Round A | **Yes.** Main 99c01e94: BSL4A to BSL4D every step RC 0000; BSL4E only its run step at RC 0016, as intended. |
| Suite 025 | **Yes.** 5 of 5 PASS, before the rebuild. |
| Clean rebuild from Git | **Yes.** RC 0, 19 min 42 s, native compiler restored. |
| Suites 011 to 025 after the rebuild | **Yes.** All PASS. |
| Production after the rebuild, with device cases | **Yes, over two runs.** Run 1 at main 8e318f36, run 2 at 85afaad3 (8e318f36 plus evidence-only PR 168; no source difference). See below. |
| Nothing installed or promoted | **Yes.** Private temporary datasets only; the distribution is a proposal. |

**The production result combines two runs.** Run 1 passed `mr10`, `mr10-coroutines-supported`, `bootstrap` (149 PASS, 1 expected SKIP) and 16 of 17 `runtime-extensions` cases, then stopped at the first failing suite. Case 194 had not failed an assertion: the pre-submit `jes-idle` check returned UNKNOWN (an idle reply with four unrecognized console lines), so the job was never submitted. Run 2, with no rebuild, ran at 85afaad3 (its `summary.json` records the revision; the only change since 8e318f36 is evidence files from PR 168) and passed `runtime-extensions` 17/17 (194 included), `bcpltime`, `bcplqsam` (175 and 176 included), `coroutines` and `coroutine-contract`. This is not an uninterrupted campaign; nothing was repeated except case 194, whose first attempt never submitted.

## Deviations from the opening record

- I2(d): the malformed-table rejection proved in NCC.1 was not repeated; BSL4E repeats the duplicate export only.
- The gate's regression is two runs (above), and the first failing case was an idle-check refusal, not a product failure.

## Qualifications carried and what BSL.4 did with them

| # | Qualification | State |
| --- | --- | --- |
| 1 | Evidence on the bench only (BSL.0 to BSL.3) | **Partly resolved.** Small text files and a hash manifest are in Git (PR 168 and the post-gate keep run, 74 more files; 653 manifest rows replaced by regenerated files, earlier rows in Git history); raw reports were deleted by the clean rebuild and were never examined by the agent. |
| 2 | Hand-derived expected values | **Carried.** No independent BCPL implementation. |
| 3 | Both ranges full (reserve G!420 to G!429, G!492 to G!499) | **Carried.** |
| 4 | Computed global references only grep-searched | **Carried.** Duplicates are still rejected at startup (RC 16), re-proved by BSL4E. |
| 5 | Compiler workspace limit (13448 words per section) | **Carried.** Largest BSL.4 tree 4150 words. |
| 6 | Sorting not stable; list API minimal; handles unchecked | **Carried** (BSL.3). |
| 7 | Exhaustion test depends on the region; partial failure not forced | **Carried** (BSL.3). |
| 8 | ABEND-tolerant run not proven live | **Carried** (BSL.3). |
| 9 | MVS-only recipients write the section table by hand | **Documented, not removed.** The manual gives a worked procedure and states the limit. |
| 10 | Suites 011 to 021 not re-run after PR 153 (BSL.1) | Already resolved in BSL.2; re-run again after the clean rebuild. |
| 11 | Nothing installed; no tape layout or manifest entry | **Carried to the release milestone.** The proposal is ready for the owner's decision. |
| 12 | Member names tested to 6 characters; EBCDIC coverage is CP037 | **Carried.** |

New with BSL.4: **(13)** the production result is two combined runs (above); **(14)** `jes-idle` reports only the `$HASP` line, so the four console lines that blocked case 194 are unknown. Candidate for the owner's later cleanup milestone: log every non-reply console line and recheck the rule for echo pairs. It was not changed.

## Next, if the owner accepts

The BSL milestone is closed (qualified). Release work is not authorized by this proposal; it needs its own owner decision, including the distribution option, the COMPBLIB or BLIB question, site-independent JCL and rights. The cleanup milestone is the owner's to raise.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): corrected run 2 revision to 85afaad3 from its summary; added the post-gate evidence keep.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure of BSL.4 (qualified) and of the BSL milestone.
