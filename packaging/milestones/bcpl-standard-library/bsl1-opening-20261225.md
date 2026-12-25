# BSL.1 — Strings and conversion (first usable version): opening record

**Status** — **OPENED by the owner, 25 December 2026** ("Close BSL0, open BSL1"). **No module may be written until the owner confirms the rules R1 to R10 below.** No install, promotion, tape or release work, and no bench run beyond what the owner later approves.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction recorded above

BSL.0 is [CLOSED (qualified)](bsl0-closure-proposal-20261225.md). Governing records: [opening proposal](bsl-opening-proposal-20261225.md) (D1 to D10), [inventory and contract draft](bsl0-inventory-and-contract-draft-20261225.md), and the registry's [family ranges](../../architecture/global-number-registry.md): **conversion G!312 to G!319, strings G!338 to G!349**. The three native-compiler facts BSL.1 builds on: separately compiled sections register through a per-application table, duplicate exports are rejected (RC 16), identifiers of at least 11 characters are not truncated (BSL.0 round A).

## Scope

Two modules, **strings** and **conversion**, with headers, a table generator, a permanent suite, and a build that uses the installed native compiler only (D5). Collections, arrays, sorting and mathematics stay in later marches.

**Proposed routines.** Strings (12, the whole range): STRLEN, STRCMP, STRICMP, STRCPY, STRCAT, STRCHR, STRRCHR, STRSTR, STRSUB, STRUPR, STRLWR, STRTRIM. Conversion (8, the whole range): ITOA, ATOI, UTOA, ATOU, ITOH, HTOI, ITOB, BTOI. Final names are fixed in the module contracts. A finding that matters: the MR10 `char-utils` helper compares `'a'<=CH<='z'`, which is correct for ASCII but **wrong on EBCDIC**, where letters sit in three separate runs (A-I, J-R, S-Z). It is not ported as is.

## Rules for the owner to confirm (R1 to R10), each with a recommendation

| ID | Rule | Recommendation |
| --- | --- | --- |
| R1 | **Names.** Family prefix, uppercase, at most 11 characters (the measured limit): `STR...` for strings, plain conversion names as above. Module (section and member) names `BSLSTR` and `BSLCVT`, within the 8-character member limit. No `HERC02` or bench names anywhere (D10). | Accept. The `STR` prefix makes string names unlikely to clash with BLIB or a user program. The conversion names are the conventional short ones and carry no prefix, so a program that declares its own routine of the same name while including `BSLCVT` gets a compile-time clash; including a header is the program's choice. A prefix such as `CV` is the alternative if the owner prefers one. |
| R2 | **Granularity.** One section per family, so an application lists `BSLSTR` and/or `BSLCVT` in its table. Splitting a family into smaller sections only if size ever matters. | Accept. The strings and conversion code is small, and per-routine sections would need many table entries. |
| R3 | **Strings and storage.** Historical length-prefixed byte strings, 0 to 255 characters. Every routine that writes takes the destination's **capacity in characters**; on overflow it returns FALSE and leaves the destination unchanged (no partial write). Routines never allocate (no GETVEC) in BSL.1. | Accept. The MR10 `STRCPY` and `STRCAT` trust the caller; bounded versions remove the classic overrun at small cost. |
| R4 | **Character set.** EBCDIC (CP037) is the character set. Classification and case mapping are written for EBCDIC, with no ASCII assumptions, and say so. Character tests (ISDIGIT, ISALPHA, ISUPPER, ISLOWER, ISSPACE, TOUPPER, TOLOWER) are **source-level functions in a `GET` header**, using no global numbers and no table entry. | Accept. Seven tiny pure functions do not justify global numbers, and the header route needs no registration. |
| R5 | **Errors.** A routine returns its result; writers return TRUE or FALSE. A second result goes in `RESULT2`. Parsers set `RESULT2` to 0 for success or an error code (1 empty, 2 invalid character, 3 overflow), defined as manifest constants in the header. No routine STOPs or aborts for a bad argument. | Accept. `RESULT2` is the historical BCPL second-result convention. |
| R6 | **Integers.** 32-bit words. ITOA handles the most negative value. ATOI and ATOU **detect overflow** and report code 3 (they do not wrap). UTOA, ATOU, ITOH, HTOI, ITOB and BTOI treat the word as unsigned. ITOH writes 1 to 8 hex digits with no leading zeros, ITOB 1 to 32 binary digits. | Accept. Reporting overflow is safer than silent wrap for input parsing (arithmetic elsewhere keeps CBR.7 wrap). |
| R7 | **Headers.** `bcpl-standard-library/include/BSLSTR` and `BSLCVT` (GET members), included after `LIBHDR`. Each declares its routines' GLOBAL numbers and the error constants, and contains no code except the R4 character functions in `BSLCHR`. Routine numbers are assigned in order inside the family range. The proposed 12 string and 8 conversion routines fill both ranges exactly, so no number inside them is spare; any later routine needs reserve numbers (G!420 to G!429, G!492 to G!499) or a new owner-approved range. Each routine's number is recorded in the registry before its header is published. | Accept. |
| R8 | **Table generator.** A small host tool reads a YAML application description (the sections it uses) and writes the `BCPLSTB` assembler source; the build job assembles it. The module manifest `modules.yaml` lists the sections and exports. The generator is a host tool for the repository's own build; it is not a release deliverable. A recipient with only MVS writes the few assembler lines by hand: the table is one `BCPLSTB` control section with an `EXTRN` and one address per section (the BSL.0 spike's `ATB` step is a working example), which the library manual will document with a worked example. Whether the release also ships a ready-made table skeleton or an MVS-resident generator is left to the release milestone. | Accept. This is the missing piece BSL.0 found. |
| R9 | **Tests.** A new permanent suite (next free number after 021, registered in YAML) with independent expected values for every routine: normal, boundary (empty, 255 characters, capacity exactly full and one short, most negative, 4294967295, 8 hex digits), invalid input, and EBCDIC character cases. Test applications are built by the native compiler in job-private datasets. | Accept. |
| R10 | **No installed objects.** BSL.1 modules are built inside each job, in temporary datasets, and are not installed into CAMB_OBJ, CAMB_LOAD or BOOT_OBJ. Packaging and installation belong to BSL.4 and the release milestone. | Accept. It leaves the clean rebuild's exact dataset inventories unchanged. |

## Plan

1. **Offline, agent (one PR):** headers, the two modules, the table generator with unit tests, the suite's test applications and expected-value files, and the registry rows for the routine numbers. Everything is checked offline; nothing runs on MVS.
2. **Bench round A (one script, one Y):** build both modules and the test applications with the native compiler, link with generated tables, run, judge.
3. **Bench round B:** the registered suite, run through the coordinator, plus the existing production selection once as a no-regression check.
4. **Closure proposal** for the owner. BSL.2 opens only on a separate yes.

## Authorization state

Authorized: this record, and writing the rules text. **Not authorized until the owner confirms R1 to R10:** any module, header or table-generator code. **Not authorized at all yet:** bench runs, installs, promotion, tape or release work.

## Revision notes

- 2026-12-25 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): corrected the wording of R1 (prefix reasoning), R7 (no spare numbers) and R8 (MVS-only recipients); no rule changed.
