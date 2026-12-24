# NCC.4 — Self-compilation fixed point: closure

**Status** — CLOSED (qualified) by owner direction on 24 December 2026 EST.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-24; owner direction recorded below

On 24 December 2026 the owner replied "Please do close NCC4 and PR its records as needed; then proceed
NCC5" to the coordinator's recommendation to accept NCC.4 as closed (qualified) with the nine
qualifications of the [closure proposal](ncc4-closure-proposal-20261223.md) as updated by the KLTD result.
The [Native Cambridge Compiler milestone](milestone-native-cambridge-compiler.md) remains OPEN.
This record does not install, promote or authorize anything. Opening NCC.5 is recorded separately.

## What was accepted

The seed `CBRCOMP` built G1 from the compiler's own eleven inputs, `CBRCOMP1` (linked from G1) built G2,
and `CBRCOMP2` was linked from G2. On both paths G0 equals G1 on the text path and G1 equals G2 (33
`IEBCOMPR` compares, RC 0). The seed, `CBRCOMP1` and `CBRCOMP2` load modules differ only in the
linkage-editor IDR link time stamp, the one field the owner listed on 23 December 2026. The four compiler
load modules compiled three fixtures on the planned paths and all 18 applications produced their fixed
markers (JOB 694). `GLOBWORD=#XC7D3F000` was predicted independently and found at section offset `0x1af0`.
The decks match the NCC.2 decks (22 of 22). Details: [round A](ncc4-round-a-20261223.md) and
[round B](ncc4-round-b-20261223.md). All bench evidence is owner-reported.

## Permanent regression

Suite **020 native-self-compilation** (020-0001 fixed point, 020-0002 applications, one job `NC4FIX`) is
registered. The owner ran it at main `29d96b54` on 24 December 2026: PASS 2 of 2, rc 0, 1m 13s, with
`check-registry` at 20 suites, 375 owners and 384 references. Evidence: the owner's
`workarea/project-regressions/20261224T001008Z-93231-8fnl0dfm`. The JES job number was not captured.

## Qualifications retained (accepted as CLOSED (qualified))

1. **Link time stamp.** Load modules differ between generations only in the four IDR time bytes (owner
   decision, 23 December 2026).
2. **Load comparison method.** `IEBCOMPR TYPORG=PO` record by record, not a hex dump of whole members.
3. **Text path against direct path.** The text-linked and direct-linked `CBRCOMP1` differ in 36 bytes, all in
   18 RX index/base register swaps, and in translator IDR record 9 (79 against 57 bytes). The byte total
   equals the NCC.2 text/direct deck difference; totals and swap patterns were compared, not each position.
   Text and direct load modules are not claimed byte-equal.
4. **Direct-linked compilers run the direct path only** (255-step limit): 6 of the 18 applications.
5. **Three fixtures only:** NCCEMPTY, NC2WORDS, NC2FLOAT.
6. **Seed dependency:** the native seed is built from the digest-checked JOB 606 interpreted compiler image.
7. **Large literals:** only `GLOBWORD` was found by an offline text scan; computed values and `#XAAAAAAAA`
   are not covered (CBR.9 rows 11 and 12).
8. **Carried items unchanged:** automatic ABEND dispatch, coroutine checking and counting, the expected
   `mr10-probes` failure, static `$LOAD$` omission, wide `MAPSTORE`, BLIB provenance.
9. **Nothing installed or promoted.** `CBRCOMP`, `CBRCOMP1` and `CBRCOMP2` existed only in job-private
   datasets. NCC.5 and later own native compiler use as a tool.

## Revision notes

- 2026-12-24 — Claude Code (Claude Sonnet 5.5): initial record.
