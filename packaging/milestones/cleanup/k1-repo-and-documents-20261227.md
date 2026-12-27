# Cleanup K.1 — repository and documents

**Status** — K.1 work prepared on branch `claude/cleanup-k1-docs`; not yet merged.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction recorded below.

## Owner direction

On 27 December 2026 the owner answered "Agree, proceed" to starting K.1 and K.2. K.1 needs no bench run. `FETCH_HEAD` is removed by the K.2 bench script, after showing it, under the owner's Y.

## What this change does

| Item | Change |
| --- | --- |
| C4 | Deleted the ten zero-byte `docs/Guide-to-*.md` placeholders (DR.0 removal candidates). `Guide-to-the-BCPL-Standard-Library.md` is not empty and is kept. |
| C4 references | Repointed three live links to the Diataxis manuals: `docs/Manual-Rebuild-BCPL-for-MVS.md` and `docs/Rebuild-BCPL-for-MVS-from-source.md` now link `project/Reference-for-Project-Tools.md`; `packaging/applications/littled-feasibility-20261103.md` links `docs/product/Tutorial-on-BCPL-Programming.md`. |
| C2 plain corrections | Fixed five broken relative links to files that moved: four QSAM test READMEs (`packaging/milestones/qsam/qsam-q3-closure-20261030.md`), `bootstrap-toolchain/probes/r2-interoperability/README.md` (`system-extensions/`), and `packaging/operations/operator-wsl-command-policy.md` (`system-extensions/bcplqsam/README.md`). |
| C3 | New `tools/checks/check_docs.py` with offline test `test_check_docs.py`. Rules D1 zero-byte docs, D2 relative links resolve (live docs only), D3 Diataxis prefix in `docs/product` and `docs/project`, D4 every such manual linked from `docs/README.md`. The live tree is clean. |

## Findings for the owner (not decided here)

| # | Finding | Why it is not a plain correction | Options |
| --- | --- | --- | --- |
| F1 | `docs/Guide-to-the-BCPL-Standard-Library.md` sits in `docs/` with a "Guide-to" name; the Diataxis manuals live in `docs/product`. | Moving or renaming it changes four BSL records, `check_bsl_consistency.py`, `test_bsl4.py` and the BSL README, and the title is a choice. | Keep (current); or move to `docs/product/Reference-for-the-BCPL-Standard-Library.md` with the tools repointed. |
| F2 | Four tools hardcode the unmanaged `HERC02.BCPL.OBJ` (deleted in K.3): `prepare-installed-runtime-consumer.py`, `prepare-runtime-object-install.py` (generated JCL would WRITE it), `prepare-runtime-object-library.py`, `prepare-runtime-object-link-probe.py` (also called by `prepare-runtime-object-execution-probe.py`). No suite, test or other tool calls them. | They are historical probes (CBR-era evidence); retiring or rewriting them changes recorded procedures. | Leave with a header note; or move to an archive path; or repoint to the managed `BOOT_OBJ`. |
| F3 | READMEs of tests 069 to 075 describe `HERC02.BCPL.OBJ(BLIB)` as the persistent object. | The registered suite uses the managed `BOOT_OBJ`; only the legacy `BCPL_RUNTIME_PDS=0` mode reads the old dataset. The text is test documentation with fixture oracles. | Add a one-line note that the registered run uses `BOOT_OBJ`; or leave. |
| F4 | `packaging/distribution/install-from-tape/ta3-rc4-tape-resident-recipient-run-20261123.md` links `scripts/ta3-rc4-recipient`, which is not in the tree. | The record is accepted evidence; the script may never have been committed. | Leave as historical; or note it. |
| F5 | 82 broken relative links remain in `packaging/archive` (49) and `packaging/milestones` (33) records. | Closure and archive records are history; AGENTS.md says not to rewrite prior evidence. | Leave; the checker skips them by design. |
| F6 | `FETCH_HEAD` in the bench checkout root. | Untracked, 0 bytes, created by a manual `git fetch`; removal is a bench file operation. | Removed by the K.2 bench script after showing it, on the owner's Y. |

The BSL line in `packaging/milestones/README.md` was reviewed and is current.

## Findings decided by the owner (27 December 2026, "Yes")

- F1 done: the Standard Library manual moved to `docs/product/Reference-for-the-BCPL-Standard-Library.md` (text unchanged, relative links adjusted; `docs/README.md`, the BSL README, `check_bsl_consistency.py` and `test_bsl4.py` follow). Historical records that name the old path were left as written.
- F2 done: deleted `prepare-installed-runtime-consumer.py`, `prepare-runtime-object-install.py`, `prepare-runtime-object-library.py` and `prepare-runtime-object-link-probe.py`, plus `prepare-runtime-object-execution-probe.py`, which could no longer run without the link probe (a consequence the owner's yes did not name explicitly). `runtime-object-promotion.md` carries a revision note.
- F3 done: a note was added to the READMEs of tests 069 and 070 to 075 (072 never mentioned the old object); the fixture oracles are untouched.
- F4: kept as a known gap. `ta3-rc4-tape-resident-recipient-run-20261123.md` links `scripts/ta3-rc4-recipient`, which is not in the tree; the record is unchanged evidence.
- F5, F6: no action (archive and milestone records are history; `FETCH_HEAD` was removed in the K.2 bench run).

## Evidence

Checked by the agent, offline: `python3 -I tools/checks/check_docs.py` prints 0 findings; `python3 -B -m unittest tools/checks/test_check_docs.py` passes (6 tests). Nothing was run on the bench.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the owner's decisions on F1 to F4.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
