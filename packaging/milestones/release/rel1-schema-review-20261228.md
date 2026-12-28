# REL.1 — manifest schema review and draft (offline)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; owner approval of D1 to D7 recorded in the [REL.1 record](rel1-opening-and-payload-decisions-20261228.md)

**Status** — DRAFT work for REL.1 (D7 b, c, d). Offline checks only; nothing frozen, built, registered or run on MVS. The frozen RC1 to RC4 manifests and registry rows are unchanged.

## What changed

| ID | Change | Where |
| --- | --- | --- |
| S1 | `native_compiler: included` and `cambridge_source: included` may coexist. The source PDS `CAMB_SOURCE` keeps group `cambridge-source` with its disclosure fields (historical, rights unresolved, provenance); the other compiler datasets are group `cambridge`. The old refusal is removed. | `tools/distribution/validate-manifest.py` |
| S2 | New optional `release.standard_library: included`, which requires the native compiler. Its four datasets (`BSL_HEADERS`, `BSL_SOURCE`, `BSL_OBJ`, `BSL_SAMPLE`) are group `bsl`, are not managed development datasets, and have **no dspal key**: members come from Git paths (`source_map`) or are built at freeze time (`generated_members`). `config/dspal.yaml` is unchanged. | validator, draft manifest |
| S3 | The "nine compiler datasets" rule becomes six: `CAMB_SOURCE`, `CAMB_ASM`, `CAMB_JCL`, `CAMB_LIBRARY`, `CAMB_OBJ`, `CAMB_LOAD`. `CAMB_BCPLDEMO`, `CAMB_LANGDEMO` and `CAMB_TESTS` have no members and are not selectable. Member counts are pinned (7, 5, 19, 8, 1). | validator |
| S4 | Tape rule enforced in the validator: `CAMB_LOAD` must carry exactly `CBRCOMP`; `ICINT20G` and `CAMB_INTCODE` are refused. | validator |
| S5 | Site-independence scan of every Git-backed member a manifest selects. | `tools/checks/check_release_site_independence.py` |

## Design alternative for S2 (owner may overrule)

Instead of `source_map`, add four BSL datasets to `config/dspal.yaml` so the BSL rows use dspal keys like every other row. For: one mechanism, and `dspal` could install the library on the bench. Against: it raises the managed dataset count from 30, so `purgebcpl`, the rebuild, the audit tool and the K.3 managed list all change and need another rebuild gate; the library is deliberately not installed on the bench. I chose `source_map` and `generated_members` because they keep the accepted bench baseline untouched. The draft is unfrozen, so switching later is cheap.

## Draft manifest

[`drafts/BCPL-0.2.0-rc1.draft.yaml`](../../distribution/manifest/drafts/BCPL-0.2.0-rc1.draft.yaml): phase `design`, 30 logical datasets (20 as in RC4, six compiler datasets, four library datasets), version `0.2.0-rc1`, VOLSER `BC0006` named but **not reserved**; no source commit and no registry reservation, so `--release` mode refuses it by design. Members the release must still produce are marked in `generated_members`: the six BSL object decks (built with the shipped compiler and compared with the tested decks), and `MANUAL`, `SAMPJCL`, `SECTAB` (REL.2).

## Site-independence findings (read-only scan of the draft)

177 Git-backed members scanned; **16 contain bench names**: `DIST_DOCS(DATASETS)` (HERC02 x5), `MR10_JCL` (IC19BLD with one JOB card, MRLANGDM, MRBCDEMO, MRREGRES), `BOOT_JCL` (six members) and all five `CAMB_JCL` procedures (NCCRT, NCCAPP, NCCREB, NCCMOD, NCCDBG). The BSL members are clean (decision D10). 35 members are binary or generated and were not scanned. Whether the RC4 installer rewrites `HERC02` at install time is not verified here; REL.2 must establish that before deciding what to change. `--strict` makes the scan fail and is the REL.2 burn-down gate.

## Agent-side checks (offline)

`test_validate_manifest_rel1.py` (draft passes, RC4 still passes, tape rule, placeholder datasets, library flag and four-dataset rule, BSL row rules, profile closure, `--release` refusal, no `HERC02` in the draft), the existing `test_validate_manifest.py` (one test renamed and re-worded: nine compiler datasets became six, a recorded S3 decision), and `test_release_site_independence.py`. Mutation tests were written to fail on the specific rule; the validator was run against RC4 and the TA.0 inventory unchanged.

## Not done (REL.1 remainder and later)

The unit-test suite for the release tools was not touched; `create-release` and `release.py` do not yet know the new groups (REL.3 tooling). No registry row, no frozen manifest, no tape, no bench run.

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): created.
