# NCC.5 — suite 021 and the native-compiler restore step (D7, D8)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-24; owner approval of D7 and D8 recorded in the [opening record](ncc5-opening-20261224.md)

**Status** — Offline work, drafted. Nothing in this record has run on the bench. The bench results of round B are in the [round B record](ncc5-round-b-20261224.md).

## Suite 021 `native-build-cycle` (D7)

Four identities, one per job, under the native-cambridge-compiler family (job-private, no `--profile`):

| Identity | Job | What it proves |
| --- | --- | --- |
| 021-0001 `nc5-library` | NCCRT | runtime objects and `NCCLIB` built by the installed CBRCOMP; `NCCLIB` defines `BLIB` (LIBCHK RC 4 expected) |
| 021-0002 `nc5-applications` | NCCAPP | three fixtures compiled, linked and run on the direct and text paths |
| 021-0003 `nc5-rebuild` | NCCREB | the sections recompiled by the rebuilt compiler; eleven equal object comparisons |
| 021-0004 `nc5-source-change` | NCCMOD | one controlled source change; the changed message once, the original not at all |

The jobs are the checked-in `native-cambridge-compiler/jcl/*.jcl` bodies, given a card by the promoted-suite runner and judged by `tools/checks/judge-ncc5`, the same judge the owner-bench script used. Prerequisites are `cbrcomp`, `camb-populated` and `boot-obj`; neither ICINT20G nor RSTCOMP is required. Offline tests: `test_registry_ncc5.py` (registration, decks, verdicts on synthetic reports shaped like JOBs 750, 752, 779 and 781). The suite has **not** been run through the registry runner on the bench.

One change to the generated JCL: comment records are now wrapped to 71 columns, because the promoted-suite JCL check applies that limit to every `//` record, comments included. The bench scripts and the checked-in members change in comment text only; `CAMB_JCL` needs repopulating before the next bench use.

## Restoring the native compiler after a clean rebuild (D8)

The clean rebuild purges `CAMB_LOAD`, so Step 2 recreates and repopulates `CAMB_LIBRARY`, `CAMB_ASM` and `CAMB_JCL` from Git but not `CAMB_LOAD(CBRCOMP)` or the NCC objects. New **Guide Step 10**, `tools/reconstruction/restore-native-compiler`, runs after Step 9 (it needs the Step 7 and 8 runtime objects):

1. checks the seed image digest and runs `tools/checks/run-ncc5-install --run` (additive `CAMB_LOAD(CBRCOMP)`; the one setup use of the bootstrap);
2. submits `CAMB_JCL(NCCRT)` and judges it with `judge-ncc5`;
3. the driver then lists `CAMB_LOAD`, `CAMB_OBJ` and `CAMB_JCL` and requires `CBRCOMP`, `NCCLIB` and `NCCREB`.

The contract-based runner has four matching operations. Its exact-inventory checks expect `CAMB_LOAD` = ICINT20G + CBRCOMP, `CAMB_OBJ` = the eight NCC members and `CAMB_JCL` = the five NCC procedures. Step 6 still expects exactly ICINT20G, as before. The guide and `tools/reconstruction/README.md` describe the step. Tests: `test_ncc5_restore.py` and extended `test_rebuild_from_source.py`, `test_reconstruction_integration.py`, `test_reconstruction_run.py`.

## Not done, still needs the owner

- No bench run of suite 021 or of Step 10. The clean rebuild and the full regression each need their own Y.
- The cleanup still asks for `DELETE` and the purge for `YES`; they were not changed to a simple Y.

## Revision notes
- 2026-12-24 — Claude Code (Claude Sonnet 5.5): record created.
