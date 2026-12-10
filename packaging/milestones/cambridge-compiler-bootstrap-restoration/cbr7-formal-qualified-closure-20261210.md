# CBR.7 — Checking and Counting

**CLOSED (qualified) by owner acceptance, 10 December 2026 EST.**
[Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)
remains open. CBR.8 — Source Restoration and Native Compiler Construction awaits its own owner opening.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner acceptance recorded below

## Owner acceptance

On 10 December 2026 EST the owner wrote "OK.... Close CBR7 and adopt the runtime fix". This record applies both: it closes the march on the scope of the [closure proposal](cbr7-closure-proposal-20261210.md), and the runtime change is adopted into the repository source by a separate, source-only pull request (PR 28). It does not open CBR.8 and does not authorize installing the runtime.

## Accepted evidence

| MVS jobs | Accepted evidence |
| --- | --- |
| 2517–2521 | Round A: eleven builds (C, K, P, CK, CP on textual CODE and direct SYSGO, plus a plain build). Entry counts 1, 10, 11, 5, 5 equal the source-derived values; entry encodings `45EB0014`, `45EB0050`, `45EB003C`; equal frame words across builds and paths; `MAPSTORE` agrees. See the [round A record](cbr7-round-a-evidence-20261210.md). |
| 2522–2525 | Round B: counter wrap modulo 2^32, huge and exact-limit frame words, malformed frame words, per-build `MAPSTORE`. Job 2525: 18 builds, 0 problems. See the [round B record](cbr7-round-b-evidence-20261210.md). |

## Accepted decisions

- D1 to D4 of the [design note](cbr7-design-note-20261210.md): counters wrap modulo 2^32; an entry is counted before the check; the limit check compares the frame with STKLIM minus W unsigned; the `#XAAAAAAAA` placeholder is built at run time in the `cbr7` CG370 profile.
- No global or X-class instruction was allocated. The `/N` default is unchanged; `/CK` and `/CP` are supported at the verified scope.
- The counting and checked-entry runtime is adopted into `bootstrap-toolchain/asm/bcplmain.asm` (PR 28, byte-identical to the candidate the jobs ran).

## Qualifications and downstream obligations

1. **Wide counts in MAPSTORE.** A count of 8 or more digits, or a negative count, can overflow the 132-byte output record and stop the program with RC 12 (job 2523). The historical `MAPSTORE` and the unreliable `PRINTWIDTH` are unchanged; candidate item for CBR.8.
2. **Code-site counters (P, CP)** are executed and printed but not compared with an independent oracle.
3. **Coroutines.** Workers, active limits and counts per activation were not tested; the CBR.4 coroutine cases use a private BCPLAPT candidate that was not integrated.
4. **Rejected entries.** Counting before the check (D2) cannot be read back, because the program ends at the rejection.
5. **Installation.** The installed `BOOT_OBJ(BCPLMAIN)` still carries the old stubs. Until the owner approves a rebuild and install, combined (`/CK`, `/CP`) output must not be run against the installed runtime. A BCPLMAIN rebuild changes a production object, so the full regression belongs to CBR.9. The `cbr7` CG370 profile (job-private) is not promoted.
6. **Reconstructed behavior.** Equality at the limit is accepted; the historical STKCK body is not recoverable.
7. **First abend.** Job 2518's S0C4 was not separately reproduced; the unguarded probe read is the likely cause.
8. **Paths.** Round B used the direct path only.
9. **Repository checks.** `check-bcplmain-canonical` and `check-native-production-build` already failed on `main` before this march (stale manifest expectations); they were not changed here.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): drafted this record from the owner's acceptance.
