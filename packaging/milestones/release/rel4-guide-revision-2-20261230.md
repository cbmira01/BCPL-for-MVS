# REL.4 — guide revision 2 and the repack tool (for owner review)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; owner direction: on 30 December 2026 06:43Z the owner chose "put the new guide in a repacked zip file" (the tape stays `BC0007`, the candidate stays `0.2.0-rc1`). Approving the guide text, running the repack and deleting `mvs-recipient` are **not** yet approved.

**Status** — Written and tested offline; nothing has run on the bench.

## What is in this change

- **The guide:** `packaging/distribution/guide/README-0.2.0-rc1.template.md`, the full text of the new `README.md`. Five placeholders (`{{CANDIDATE}}`, `{{VOLSER}}`, `{{AWS_NAME}}`, `{{AWS_SHA}}`, `{{SOURCE_COMMIT}}`) are filled from the registry and the old zip. `tools/distribution/repack-release --check` prints the finished text and its SHA-256 and writes nothing.
- **The tool:** `tools/distribution/repack-release` with `--check` and `--run`, and 9 tests (`test_repack_release.py`, including a real commit and push in a throwaway repository).
- **Round B default:** `run-rel4-round-b` takes the archive path from the registry's `archive_path` when it exists, so later rounds use the repacked zip.

## What `--run` does (two upper-case Ys)

1. Gate: on `main`, no tracked changes, equal to `origin/main`; the registry row is `publication_authorized: false` and has not been repacked; the old zip's SHA-256 equals the registry's `archive_sha256`; its `SHA256SUMS` matches its entries; the tape image inside equals the registry's `aws_sha256`.
2. **First Y:** writes `workarea/create-release/20261229T230253Z-29357/repack-1/BCPL-0.2.0-rc1-BC0007.zip` (a new folder; the old zip is never touched) and `repack.json`. It checks that the **only** differences from the old zip are `README.md` and `SHA256SUMS`: the tape image, `BOOT.jcl`, `BT2.jcl`, the manifest, `VERIFICATION.json` and the notices are byte-identical.
3. Shows the registry change. **Second Y:** edits only that candidate's block, keeps the old digest as `superseded_archive_sha256`, sets `archive_sha256` to the new digest, adds `archive_path` and `guide_revision: 2`, commits it to `main` and pushes. A decline leaves the registry unchanged and the new zip in place.

The tool touches no MVS, no tape and no dataset, and publishes nothing. A second repack is refused (it would need a design change).

## What the guide claims, and what supports it

| Guide statement | Supported by |
| --- | --- |
| Profiles 11/94, 20/139 and 29/218 | Round C inventory (owner-reported) |
| 80 MR10 cases: language 11, BCPL 17, regression 12, in MR10 and COMBINED | REL.3 run and round C |
| NCCRT 18 steps with LIBCHK 0004, NCCAPP 37, NCCREB 41 (NATIVE), SAMPJCL prints EX1EXP once | REL.3 recipient proof and round C |
| Install step counts 14, 29 and 42; `T` steps 4, 10 and 14 | Round B |
| `devinit 480 <path> ro`, remount before every tape job | Round B (the drive unloaded after each job) |
| About 5,700 tracks for all three profiles | REL.3 preflight counted 5,656 for all targets; round A allocated 6000 |
| Stock users HERC01 to HERC04 can allocate; reader port 3505, printer `prt00e` | Round A; the TK5 default, stated as "the project used" |
| "Project scripts, not a person, carried out the second install" | Rounds B and C |
| Not claimed: source rebuild, record-byte identity, independent IPL, other TK5 builds, outside runs | Unchanged from revision 1, extended |

Not verified by anything in the repo: that the guide is understandable to someone outside the project. The proposed guide trial (a person following only this text on `mvs-recipient`) is the test for that and is not yet decided.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): created.
