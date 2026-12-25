# BSL.0 — Inventory and contract draft

**Status** — **DRAFT for owner review.** BSL.0 is open ([opening record](bsl-opening-proposal-20261225.md)). Nothing here allocates a global number, authorizes bench work or fixes a public name.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction recorded in the opening record

## 1. Inventory

**BLIB (historical, preserved).** Its public routines already cover part of the first cohort, so BSL wraps or aliases them instead of duplicating (D9): WRITES, WRITEN, WRITED, WRITEO, WRITEOCT, WRITEHEX, WRITEX, WRITEF, READN, PACKSTRING, UNPACKSTRING, GETBYTE, PUTBYTE, MOVEBYTES, COMPAREBYTES, RANDOM, MULDIV, GETVEC, FREEVEC (registry rows G!60 to G!99). BSL never renames or replaces them.

**MR10 helpers** (`mr10-kit-compiler/library/`, interpreter-hosted, source candidates only): `string-utils`, `char-utils`, `integer-utils`, `memory-utils`, `numeric-conversion`, `random`, `line-io`, `getvec-freevec`. Their G101 to G116 numbers are MR10-local and are **not** carried over.

**Staged native candidates** (`bootstrap-toolchain/library/`, copied unchanged, never accepted as native): `integer-utils` (ABS, MIN, MAX, SIGN, GCD, IPOW), `string-utils` (STRLEN, STRCMP, STRCPY, STRCAT, STRCHR), `memory-utils` (MEMCPY, MEMSET, MEMCMP, VECCOPY, VECCLEAR). They use G!85 GETBYTE and G!86 PUTBYTE. MEMCPY is forward-copy only.

**Global numbers.** [`tools/checks/scan_global_declarations.py`](../../../tools/checks/scan_global_declarations.py) (new, with tests) scans every `GLOBAL` declaration in the repository against the registry rows. On main at the time of writing: **193 numbers in G!150 to G!699 are in no registry row and no declaration, in 55 runs, the longest 19.** It is a text scan: computed references (`G!n` in code, assembler tables, runtime-built numbers) are not covered, so every number below stays a candidate until the checks in section 4 pass.

## 2. Contract draft (to decide in review; each is a proposal)

| Topic | Proposal |
| --- | --- |
| Strings | Historical length-prefixed byte strings (D6). Destination storage is the caller's; routines that allocate say so and use GETVEC, the caller frees with FREEVEC. Character classes and case mapping are EBCDIC-aware. No implicit translation of binary data. |
| Words | 32-bit BCPL words. Every integer routine states signedness, overflow wrap (CBR.7 wrap mod 2^32) and division semantics. |
| Errors | A routine documents its failure value, and sets RESULT2 where a reason helps. No routine ABENDs or STOPs for bad arguments unless documented. |
| Registration | Per-module section with its exports as public globals (D3). **Correction to the D3 wording:** NCC.1 proved registration through the approved *link-selected section address table* ([NCC.0 static sections](../native-cambridge-compiler/ncc0-static-sections-20261217.md)): each application links a small assembled `BCPLSTB` table listing exactly the additional sections it uses, and `BCPLSECT` registers their exports at startup, rejecting duplicates (RC 16). Linking a module object alone registers nothing. So BSL needs **a per-application table**, which a YAML-driven generator can produce from the module manifest, and selective linking is natural: an application lists only the modules it uses. The spike checks this, selective linking and duplicate rejection. |
| Names | Public routine names and member names must fit the compiler's and IEWL's limits. The longest identifier the native compiler and the 8-character member name accept is **unverified**; the spike measures it before names are fixed. |
| Headers | One `GET` header per family declaring globals and manifest constants, no code. Versioning in the module manifest (`bcpl-standard-library/modules.yaml`, YAML). |
| Site independence | No `HERC02` or bench dataset names in headers, sources, examples or manual (D10). Build tooling resolves logical names from `config/dspal.yaml`. |

## 3. Proposed number budget (candidate, NOT allocated)

First cohort estimate: about 70 public routines (strings 12, conversion 8, mathematics and bit basics 16, arrays 10, sorting 8, collections 16). Families would sit inside single runs, with the rest held in reserve:

| Family | Candidate run | Slots |
| --- | --- | --- |
| Conversion | G!312 to G!319 | 8 |
| Strings | G!338 to G!349 | 12 |
| Sorting | G!362 to G!369 | 8 |
| Collections | G!371 to G!389 | 19 |
| Arrays | G!391 to G!400 | 10 |
| Mathematics and bit basics | G!434 to G!449 | 16 |
| Reserve | G!420 to G!429, G!492 to G!499 and the smaller free runs | 18 plus |

That is 73 numbers plus reserve against about 70 routines, so headroom is thin: BSL.0 should trim the routine list or fall back to option D (family dispatcher for rare routines). Final allocation needs the owner's approval of the exact list and recording in the registry first.

## 4. Checks before any number is proposed for approval

1. Re-run the scan on current main and compare the candidate runs with its output.
2. Search computed references: `G!n` and `GLOBAL!n` in BCPL, global-base displacement `4*n` in the assembler runtime sources, and tables generated by tools. Report anything touching the candidate runs.
3. The spike: link a module that exports a candidate number together with the full runtime and BLIB and confirm no collision is reported, plus the duplicate-export rejection case.
4. Add to the registry, in the BSL.0 change, the compiler declarations it omits (TRNHDR and the other native compiler headers and members) and the G!3 and G!112 entries (see the opening record).

## 5. Spike and round A (prepared, not run)

Sources are in [`bcpl-standard-library/spike/`](../../../bcpl-standard-library/spike/README.md); the runner is `tools/checks/run-bsl0-spike` and the owner's single bench script is `tools/checks/run-bsl0-round-a`. Offline, the agent ran: the deck checks (no bootstrap compiler step, no permanent write, columns, step limit) and 19 unit tests, which include the judge against synthetic reports. **No job has run.**

| Job | Cases | Expected (independent arithmetic: 20+2*3, 7*7, 7*7*7) |
| --- | --- | --- |
| BSL0A | module compiled direct (`/`) and text (`/LN/` + IFOX) paths; application linked with the module in both orders and with the text-path module; selective link of an application that never calls the module, with the empty table | Every step RC 0. Three runs print `BSL0 SPIKE PASS` (values 26, 49, 343), the selective run prints `BSL0 SELECTIVE PASS`. Two export names share their first 8 letters on purpose, so a truncating lexer would show |
| BSL0B | two sections exporting the same numbers, both listed in the table | Link RC 0, run RC 16 (as NCC.1 cases 541 to 547), no pass line |

G!338 to G!340 are used test-locally to see the candidate numbers coexist with the full runtime and BLIB; that is not an allocation. The script reads `CAMB_LOAD(CBRCOMP)`, `CAMB_OBJ` and `CAMB_LIBRARY(LIBHDR)` and writes only job-private temporary datasets, so nothing needs rolling back. It asks for one upper-case Y before submitting. Round A also leaves open what it cannot show: the 8-character member limit and library-wide names stay for the contract review.

## Revision notes

- 2026-12-25 — Claude Code (Claude Sonnet 5.5): created.
