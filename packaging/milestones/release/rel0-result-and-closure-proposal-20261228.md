# REL.0 — bench result and closure proposal

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; result is owner-reported output, closure is a proposal for the owner

**Status** — REL.0 gate PASSED on the bench, owner-reported 27/28 December 2026 EST. REL.0 **CLOSED (qualified)** by the owner on 28 December 2026 ("proceed rel1", answering the closure card); the four qualifications below stand.

## Result (owner-reported, from the pasted gate output)

| Item | Value |
| --- | --- |
| Revision | `main` 98417a69 (clean tree, equal to origin) |
| Script | `tools/checks/run-rel0-rebuild-gate` (stage 0 offline RC 0; rebuild RC 0; production RC 0; promoted RC 0; gate RC 0) |
| Rebuild | `REBUILD COMMANDS COMPLETED`, total 10m 17s. Purge JOB 4981, allocation JOB 4983, CBR9BLD JOB 5044, CBR9INST JOB 5055, NCCINST JOB 5090, NCCRT JOB 5092. |
| Production (8 suites, with device cases) | 13m 01s. mr10 12, mr10-coroutines-supported 5, bootstrap 149 PASS + 1 SKIP (083), runtime-extensions 17, bcpltime 4, bcplqsam 17, coroutines 13, coroutine-contract 2: 219 PASS, 1 expected SKIP, 0 FAIL, 0 BLOCKED. |
| Promoted, NCC and BSL (15 suites, 011 to 025) | 37m 15s, no skips: icint20g 9, icint20-interp 42, native-float 5, native-checking 30, native-compiler-build 8, native-runtime-candidate 17, native-compiler-equivalence 18, native-section-contract 13, core-runtime-diagnostics 4, native-self-compilation 2, native-build-cycle 4, bsl-strings-conversion 2, bsl-math-arrays 2, bsl-sorting-collections 2, bsl-integration 5. |
| Coordinator summaries (owner's `workarea/`, not in Git) | `project-regressions/20261228T004341Z-63291-kbn7b1f2/summary.json`, `.../20261228T005643Z-84458-gmbs7alj/summary.json` |
| Gate logs (owner's `mvs-state/`, not in Git) | `mvs-state/rel0-rebuild-gate/20261227T235531Z` |

One uninterrupted run, no reruns. Evidence the agent checked itself (offline unit run 1460 OK, rehearsal of the script) is recorded in the [opening record](release-opening-20261227.md); this table is what the owner reported from the target system. The `workarea/` summaries are lost at the next clean rebuild; the hashes are not recorded here.

## Qualifications proposed for closure

1. The rebuild ran on the long-lived TK5 that has run every earlier job. A build from an untouched TK5 is still not on record, and the unpinned TK5 download in the image build is unverified.
2. The result is evidence about `main` 98417a69 on the owner's bench only; the `workarea/` summaries and gate logs are not committed.
3. No installation, promotion, tape or publication took place. The BSL remains uninstalled.
4. The rebuild guide was not corrected because the run showed no error; its regression section still quotes the historical DR.5 and CO.6 counts.

## What the milestone needs next (for the owner to choose; none is opened)

| Candidate march | Why | Notes |
| --- | --- | --- |
| REL.1 Payload decisions | The release content is undecided: whether the BSL goes on tape ([BSL distribution proposal](../bcpl-standard-library/bsl4-distribution-proposal-20261226.md)), which library (BLIB or COMPBLIB) and native BLIB vs LIB, and the manifest schema carrying `native_compiler` with `cambridge_source`. Cal's tape rule stands: only the MR10 kit compiler and the native Cambridge compiler with its library. | Offline design and decisions first; no bench. |
| REL.2 Site-independent recipient path | JCL without `HERC02` names or a job card, the missing recipient script (known gap), and a recipient-side install check. | Needs the REL.1 payload. Bench round later. |
| REL.3 Tape build and install-from-tape verification | Build the release tapes and prove an install from tape. | Existing `tools/distribution/` tooling; separate Y per MVS-changing stage. |
| REL.4 Untouched-TK5 proof | Build from a fresh container (the second-container plan in the [superseded proposal](release-opening-proposal-20261227.md)), ideally from the release tapes alone. | Strongest proof; optional digest check of the TK5 download. |
| REL.5 Rights and publication | Rights are unresolved (preserve-first, no new grant); public-release audit refresh; release notes. | Owner decisions; publicity material stays out of the repo. |

Recommendation: close REL.0 (qualified) and open REL.1 as offline decisions only, with REL.4 placed before any publication so the release tapes are what is proven.

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): result recorded and closure proposed.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure.
