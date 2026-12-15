# RTR.2 — Coordinator host selection

**Status** — OPEN, host integration tested on 15 December 2026 EST

**Prepared by** — ChatGPT Codex (GPT-6), 15 December 2026. Owner direction recorded below.

The owner directed publication of the independent comparison and planner
and continuation into coordinator integration and CLI selection. The base
is [9ecfba51](https://github.com/cbmira01/BCPL-for-MVS/commit/9ecfba51b4c9ee79b7e1cbad860895e3921b4f98).
The [opening](rtr2-opening-20261214.md) and [baseline](rtr2-baseline-20261215.md) govern.

## Agent observations

The coordinator obtains ordered selections from the registry and checks
them against the existing adapter preflights. Named execution still uses
the existing drivers. Host operations support owner numbers, permanent
aliases, registry identities, families and detailed shared-unit listings.

- The two complete compact outputs matched the frozen listing. All 32
  separate command invocations covering each historical suite in each
  host mode also matched, including footers and successful return codes.
- An in-process CLI sweep reused one registry and one adapter preflight.
  With execution intercepted, the requested rows matched the frozen inventory
  for 320 identities, 320 primary aliases, 16 numeric suites and five families.
- The 32 focused tests passed. The full host group passed 1,000 tests.
  All 813 distribution tests, coordinator preflight and bootstrap input
  verification passed. DEBUGINT alone returned RC 1 for the unchanged
  whole-file BCPLMAIN comparison. See the [prior evidence](rtr1-verification-20261214.md).
- The registry check passed with 320 owners and 329 historical references.
  The new operator examples increased scanned citations to 11,219 in 449 files.

## Remaining work

Enable new run selectors with selective adapter dispatch and policy checks.
Carry both identities and all actual outcomes into execution reporting.
Preserve existing evidence, failure handling and qualifications. No JES,
device or dataset operations occurred. Owner verification and closure remain open.
