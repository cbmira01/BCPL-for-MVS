# NCC.4 — Closure proposal (draft for the owner)

**Status** — ACCEPTED by the owner on 24 December 2026: see the [closure](ncc4-closure-20261224.md). Closure, and any qualification below, is the owner's decision.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-23; owner direction recorded in the [opening](ncc4-opening-20261223.md)

This proposal states what NCC.4 showed, what it did not show, and the qualifications the author
suggests the owner carry. It does not open NCC.5, install anything or authorize a JES submission.
Evidence is marked **owner-reported** (bench output the owner passed on) or **agent-checked**
(offline, repeatable from this repository).

## What was demonstrated

| Contract item | Evidence | Source |
| --- | --- | --- |
| Seed `CBRCOMP` builds G1 from the compiler's own sources | JOB 692 and JOB 694, 11 inputs, both paths | owner-reported |
| G1 equals G0 on the text path, G1 equals G2 on both paths | 33 `IEBCOMPR` compares, all RC 0 (JOB 692, JOB 694) | owner-reported |
| `CBRCOMP1` linked from G1 and `CBRCOMP2` from G2, byte-equal modulo the approved field | `KLSD`, `KL12`, `KLDD` each one unequal IDR record, link time bytes only (JOB 694) | owner-reported, judge enforced |
| D6 `GLOBWORD=#XC7D3F000` by independent prediction | `C7D3F000` at section offset `0x1af0` in the BCPL G2 decks, text and direct | owner-reported run, decoded by the runner; offline decode tests agent-checked |
| Dumps equal the NCC.2 decks | 22 of 22 identical | owner-reported |
| Execute both generations against independent expected results (D4) | 18 applications, three fixtures, four compiler load modules, fixed markers | owner-reported |
| Private, nothing installed or promoted | job-private datasets only, `BOOT_OBJ` and `CAMB_*` untouched | by construction, agent-checked in the job decks |

D1 to D6 were approved on 23 December 2026 and are all exercised by JOB 694. JOB 693 exposed a
job-design flaw (load compares ran before the fixtures and skipped them), not a compiler difference,
so D5 (stop on a G1/G2 difference) was not triggered by any generation difference.

## Suggested qualifications

1. **Link time stamp.** The load modules differ between generations in the four IDR time bytes.
   The owner approved listing exactly that field on 23 December 2026. Executable content is equal.
2. **Load module comparison method.** Load modules were compared with `IEBCOMPR TYPORG=PO`
   (record by record), not by a hex dump of the whole library member.
3. **Text path against direct path (KLTD).** The text-linked and direct-linked `CBRCOMP1` differ in
   36 text bytes, all in 18 RX index/base register swaps of the kind NCC.2 accepted for objects, and in the
   translator IDR record (79 against 57 bytes). The byte total equals the NCC.2 text/direct deck difference
   (36). Matching totals and swap patterns were checked, not each position. NCC.4 does not claim text and
   direct load modules are byte-equal, and the fixtures ran through both variants.
4. **Direct-linked compilers run the direct path only** (255-step limit), 6 of the 18 applications.
5. **Three fixtures only.** NCCEMPTY, NC2WORDS and NC2FLOAT. The wider NCC.2 fixture set, counting
   options and larger programs are not run through `CBRCOMP1` or `CBRCOMP2`.
6. **Seed dependency.** The seed is the native `CBRCOMP` built from the digest-checked JOB 606
   interpreted compiler image (D1). The fixed point shows G1 equals G2, not that the seed's own
   code is correct beyond what it produced.
7. **Literals above 2^31.** Only `GLOBWORD` was found by the offline scan and it was predicted and
   found. Computed large values and `#XAAAAAAAA` are not covered (CBR.9 rows 11 and 12 stay open).
8. **Carried items, unchanged:** automatic ABEND dispatch, coroutine checking and counting, the
   expected `mr10-probes` failure, static `$LOAD$` omission, wide `MAPSTORE`, BLIB provenance.
9. **Nothing installed.** `CBRCOMP`, `CBRCOMP1` and `CBRCOMP2` exist only inside JES jobs. Native
   compiler use as a tool, installation and promotion belong to NCC.5 and later.

## Permanent regression suite

Suite **020 native-self-compilation** is registered (YAML, one owner per identity, 20 suites,
375 owners, 384 references) with two identities sharing the job `NC4FIX`:

- 020-0001 `nc4-fixed-point`: objects on both paths and load modules between generations.
- 020-0002 `nc4-applications`: the 18 applications against the fixed markers.

Agent-checked offline: the registry validator, 54 registry tests, 5 suite 020 registration and
verdict tests (a load difference fails only 0001, a wrong application output fails only 0002).
**Owner-reported (24 December 2026, main `29d96b54`):** `check-registry` passed (20 suites, 375 owners,
384 references) and `run-project-regressions --run --suite 020` returned PASS 2 of 2, rc 0, in 1m 13s,
evidence under `workarea/project-regressions/20261224T001008Z-93231-8fnl0dfm`. The JES job number was
not captured in the pasted summary.

## What the owner decides

- Whether NCC.4 is CLOSED, CLOSED (qualified) with the list above (or changed), or stays open.
- NCC.5 remains unopened.

## Revision notes

- 2026-12-23 — Claude Code (Claude Sonnet 5.5): initial draft.
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): KLTD classified and suite 020 run (owner-reported); qualification 3 and the suite section updated.
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): status line points to the closure record.
