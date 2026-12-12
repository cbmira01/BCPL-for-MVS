# CBR.9 round B2 evidence: restored compiler image built and installed additively

**Status** — Round B2 PASSED (owner-reported target evidence); `CAMB_INTCODE(RSTCOMP)` installed 12 December 2026
**Prepared by** — Claude Code (Claude Sonnet 5.5), 12 December 2026; owner direction and approvals recorded below

Governing design: [restored-build design](cbr9-restored-build-design-20261212.md) (D9 to D13). The owner approved D9 to D13 ("Ah that's it; proceed", 12 December 2026) and approved the image-only install on a decision card (12 December 2026).

## Evidence the agent checked itself

- Offline tests for `tools/bootstrap/build-restored-compiler` (20) pass on `main`, including the four-byte PACKSTRING edit, token-stream comparison, spool-noise removal and label-only classification.
- Source reading of `tools/checks/cbr5-compiler.py` explains the two remaining image differences (below).

## Owner-reported target evidence

| Job | What | Result |
| --- | --- | --- |
| 3846 | First build | Failed in the host stage: unit begin marker not found (DD * block size ahead of the member). Fixed in PR 75. |
| 3853 | Second build | 48 steps RC 0; regenerated BLIBI SHA256 differed from CBR.3 (wrong BLIB source, two-byte TRNB). Fixed in PR 76. |
| 3858 | Third build | 54 steps RC 0; BLIB variants identical; no oracle match. The `BYTESPERWORD` manifest is never read by the MR10 `blib` source. Fixed in PR 77. |
| 3865 | Fourth build | Variant B matched the BLIBI in `CBR6COMP`; IEBGENER banner lines leaked into extracted units and an empty first BLIBI module was kept. Fixed in PR 78. |
| 3871 | Fifth build (current `main`) | 54 steps RC 0. BLIBI variant B SHA256 `dd9a7d95...` equals the CBR.3 record. 13 modules. Image SHA256 `d957d65b...`. |
| 3881 | `--install --image-only` | ASM, LKED, CPY, V1 (float smoke test) all RC 0. `CAMB_INTCODE(RSTCOMP)` reads back identical. `BOOT_INTCODE`, `MR10_LOAD` and `CAMB_OBJ` member listings unchanged. `CAMB_LOAD` untouched. |

**Finding: the BLIBI.** The CBR.2 BLIBI is the MR10 kit `blib` compiled with a four-byte `PACKSTRING` (`I = N/4`, `S!I := 0`, `PUTBYTE(S,I,X)`, as in `cambridge-compiler/tests/icint20/packstring.bcpl`). The regenerated module reproduces the CBR.3 SHA256 and the module in `CBR6COMP` exactly.

**Comparison with `CBR6COMP` (by export set).** Eleven of 13 modules are identical: BCPL, SYN, LEX, TRNA, TRNB, CGB, CGC, CGD, BLIBI, ICLIB and the wrappers (including G!311). CGA and CGE differ beyond label numbers, as expected from the profile (`cbr6float` against `cbr8float`):

- CGA: `cbr8` keeps the historical `PACKSTRING` calls (a call to G!66 where `cbr6` had an inline target-pack form), plus static-cell renumbering.
- CGE: `cbr7` replaces `PUTFW(#XAAAAAAAA)` with `PUTFW(SENTINEL())` and appends the `SENTINEL` helper.

## Qualifications

- The restored image is not byte-identical to `CBR6COMP` by design (CGA and CGE). Behavioral equivalence is tested in round C, not here.
- BOOTHOST services (G!15, 26, 29, 33, 39) still come from the candidate ICLIB (module 11); the BOOTHOST module itself is absent.
- `CAMB_LOAD(ICINT20G)` was not rewritten in B2; the clean rebuild (B4) will build it from the tracked interpreter source.

## Rollback

`tools/datasets/dspal rm CAMB_INTCODE RSTCOMP`

## Next

B3 (this PR set): stage 6B wired into the reconstruction contract. B4, the full destructive rebuild, needs the owner's typed acknowledgment through `tools/reconstruction/authorize`. Round C regression follows.

## Revision notes

- None yet.
