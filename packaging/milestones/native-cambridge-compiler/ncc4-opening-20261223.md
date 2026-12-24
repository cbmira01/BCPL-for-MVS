# NCC.4 — Self-compilation fixed point

**Status** — OPENED by owner direction on 23 December 2026 EST. CLOSED (qualified) on 24 December 2026, see the [closure](ncc4-closure-20261224.md).
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-23; owner direction recorded below

On 23 December 2026 the owner replied "Let's open NCC4 as you recommend" to the
coordinator's recommendation, made after [NCC.3 closure](ncc3-closure-20261223.md).
That approves the opening and the terms below. D1 to D6 were approved the same day, below. Starting revision on main is `845030b`. The
[milestone](milestone-native-cambridge-compiler.md) remains OPEN. The
[approved execution contract](ncc0-execution-contract-20261218.md) governs, including
its stage and load comparison rules. No JES submission, installation, promotion,
release or tape production is authorized by this record. Each bench round needs
separate owner authorization.

## What this march must show

Per the contract row for NCC.4: the seed `CBRCOMP` produces stage 1 objects from the
compiler's own sources; link `CBRCOMP1`, repeat with identical inputs for stage 2;
link `CBRCOMP2`; require byte equality and execute both generations against
independent expected results.

| Name | Built by | Output |
| --- | --- | --- |
| G0 objects | Bootstrap compiler (RSTCOMP under ICINT20G) | Reference objects and the seed `CBRCOMP` (NCC.1/NCC.2 images) |
| G1 objects | Seed `CBRCOMP` | Stage 1 objects, linked into `CBRCOMP1` |
| G2 objects | `CBRCOMP1` | Stage 2 objects, linked into `CBRCOMP2` |

Fixed point: G1 and G2 object decks byte-identical (ordered FB80 records, sequence
and date fields included). G1 against G0 uses the NCC.2 comparison rules and the
three accepted spelling exceptions only.

## Inherited qualifications and their handling here

| Item | Source | Handling in NCC.4 |
| --- | --- | --- |
| Three CODE spelling differences (NC2FLOAT 122, LEX 2066, CGD 2005): restored `X'80000000'` versus native `F'-2147483648'`, same aligned fullword | [NCC.2 closure](ncc2-closure-20261223.md) | The only exceptions allowed in G1 versus G0. G1 and G2 are both native output, so G1 versus G2 allows none. |
| BLIB provenance (CBR.9 row 16) | [NCC.3 closure](ncc3-closure-20261223.md) | Freeze one BLIB (and COMPBLIB for the compiler link) by digest. All generations link the same members in the same order. |
| Literals above 2^31 (row 11), PUTFW sentinel `#XAAAAAAAA` (row 12) | CBR.9 ledger | Offline scan below. Confirmed in round A. |
| `$LOAD$` omission (row 3), wide MAPSTORE (row 8) | CBR.9 ledger | Expected to have no effect on compiler sources. Confirmed or refuted by round A evidence, not assumed. |
| Automatic ABEND dispatch, coroutine checking/counting, mr10-probes failure | NCC.3 closure | Stay carried. |
| Stack, region and JES wait limits | NCC.0 contract | Measured in round A before any G2 work. |

## Offline source scan (agent-checked at opening, text search only)

Searched `richards-bcpltape/bcplib/bcpl/` (`bcpl`, `syn`, `trn`, `cg` and the `*hdr`
headers) for hexadecimal literals of eight digits beginning 8 to F, hexadecimal
literals longer than eight digits, decimal literals of ten or more digits, and
`AAAAAAAA`. One hit:

- `bcpl` line 458: `MANIFEST $( GLOBWORD=#XC7D3F000`, a high-bit hexadecimal literal.
  The CBR.9 row 11 qualification (report-only large literals) therefore **does touch
  the compiler**. Round A must predict its encoded bytes independently from the
  source value and check G0 and G1 against that prediction.

No `#XAAAAAAAA` and no decimal literal of ten or more digits was found. The search
cannot find computed values. Round A repeats it over the exact prepared inputs.

## Terms (approved with the opening)

1. **Pinned inputs.** One main commit for sources, headers, options, MVS date input,
   Core Runtime objects, BLIB and COMPBLIB, section table and link order, with digests.
   G1 and G2 use identical date inputs; a date change invalidates the comparison.
2. **Byte-identical objects** G1 against G2. Link-edit variance is limited to
   individually identified non-executable metadata, listed before the link.
3. **Private.** `CBRCOMP`, `CBRCOMP1`, `CBRCOMP2` and all objects stay in job-private
   or candidate namespaces. Nothing installed or promoted. BOOT_OBJ and CAMB_* untouched.
4. **Permanent regression.** One new suite for the result, registered in the
   [registry](../../../tests/registry/suites.yaml) (YAML), one owner per identity,
   coordinator unchanged, no profile change.
5. **Limits first.** Round A measures stack, region and JES wait before the full campaign.
6. **Baseline suites** stay green and are not rerun without cause.

## Decisions D1 to D6 (approved by the owner on 23 December 2026)

| ID | Decision | Recommendation |
| --- | --- | --- |
| D1 | Seed: the digest-checked JOB 606 interpreted compiler image (SHA-256 `dd52dd27…cf2a83`, `workarea/ncc2-entry-z6_ra7fk/NC2CGB/candidate.intcode`), from which the job builds the native seed `CBRCOMP` exactly as NCC.2 does | Use the NCC.2 image. Fewer changed variables. *Clarified after approval: the saved JOB 606 object is the interpreted compiler image, not a native load module. The owner accepted the clarification on 23 December 2026.* |
| D2 | Corpus: the ten compiler sections, as in NC2FRONT, NC2TRANS and NC2GEN | Yes. G0 is already in hand. |
| D3 | Both paths (text via IFOX00 and direct SYSGO), as in NCC.2 | Both. |
| D4 | Beyond byte equality, G1 and G2 compilers compile the NCC.2 application fixtures and the results run | Yes, reusing suite 017 fixtures and expected outputs. |
| D5 | On a G1/G2 difference: stop, preserve evidence, no retry without cause | Yes. |
| D6 | `GLOBWORD=#XC7D3F000`: confirm by independent byte prediction, not tolerance | Yes. |

The owner approved D1 to D6 as recommended on 23 December 2026. Each bench campaign still needs separate authorization.

## Planned bench rounds

One consolidated, copy/paste-ready WSL script per round, drafted for the owner to run.

- **Round A.** Offline preflight and input freeze, literal predictions, limits
  measurement, then G1: the seed compiles the ten sections on both paths, link
  `CBRCOMP1`, compare G1 with G0 under the NCC.2 rules.
- **Round B.** `CBRCOMP1` compiles the same sources to G2, link `CBRCOMP2`, compare G2
  with G1 byte for byte, run both generations on the fixtures, register the permanent
  suite offline for a coordinator run.

Closure needs the fixed point demonstrated with job evidence and owner acceptance.
This record does not open NCC.5.

## Revision notes

- 2026-12-23 — Claude Code (Claude Sonnet 5.5): recorded approval of D1 to D6 and the D1 clarification.
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): status line points to the closure record.
