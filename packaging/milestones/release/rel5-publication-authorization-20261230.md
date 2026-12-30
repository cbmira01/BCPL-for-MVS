# REL.5 — publication authorization for 0.2.0-rc1

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; owner approval recorded below. This is not legal advice.

**Status** — The owner **authorized** publication on 30 December 2026 at 17:34:42Z. **Nothing is tagged or published yet.** Tagging and the GitHub release are the owner's own steps, listed at the end.

## What the owner said yes to

The yes was an answer to a decision card, not a typed sentence. The owner chose **"Yes, publish it"** on the card "Publish 0.2.0-rc1 as a public GitHub prerelease, with the rights stated as unresolved?". The card named the zip, its SHA-256 and the tag, and said: "A yes covers the manifest's workarea/ path as it stands. You could take the prerelease down later, but not copies people have already downloaded. Your yes is recorded in a PR to merge. You then run one command to push the tag, and attach the zip on GitHub's release page yourself."

The route was decided earlier the same day (H1 A, 15:26Z, see the [opening record](rel5-opening-and-decisions-20261230.md)): publish the way RC4 was published, as a prerelease with rights stated as unresolved. The note to Martin Richards stays on hold; nothing published says or implies he was contacted.

## Exactly what is authorized

| Item | Value |
| --- | --- |
| Candidate | `BCPL-0.2.0-rc1`, volume BC0007, guide revision 3 |
| Asset | `BCPL-0.2.0-rc1-BC0007.zip` (repack-2), one file |
| Archive SHA-256 | `b7bb3d5e15e61a621de33372254e74160157d7f4e410207350bd643d47492dc0` |
| Tape image SHA-256 (unchanged) | `0bc69bf2db4dfb20de10fd82e6867ac3b644016f00a51b134f1926700810a2db` |
| Frozen program source | `7630ffc471551223aa37cb87277886d01fc0e9e1` |
| Tag | `v0.2.0-rc1`, annotated, on the `main` commit current when the tag step runs |
| Release type | GitHub **pre-release**, not "latest" |
| Notes | [0.2.0-rc1-RELEASE-NOTES.md](../../distribution/publication/0.2.0-rc1-RELEASE-NOTES.md), rendered with the archive digest by `publish-release` |

**Not authorized:** any other archive (the original `4dc4857c…`, repack-1 `137ad8eb…`, or any later repack, which also voids this record because the check below requires the archive digest above), a final release, any message to rights holders, or any publicity.

## Accepted at the owner's yes

- **One privacy REVIEW line.** `check-rel5-zip` found the relative path `workarea/` in the manifest `BCPL-0.2.0-rc1.yaml` (the `producer_inputs.evidence` field, `workarea/rel3-prepared/20261229T215949Z`). It is a relative project path, not a user name or home directory; the manifest is frozen and byte-identical to the verified candidate. The owner accepted it as it stands.
- **Rights unresolved.** The zip's frozen notices and the guide say so; the guide lists the parts by origin, marking what is documented, what is the owner's statement and what is the project's own reading.
- **Not claimed:** the qualifications in the [REL.3](rel3-result-and-closure-proposal-20261229.md) and [REL.4](rel4-result-and-closure-proposal-20261230.md) records stand: no run by anyone outside the project; the second TK5 shares the first one's image and host; nobody has followed the guide by hand.
- A prerelease can be taken down later, but copies already downloaded cannot be recalled.

## Result of the second repack (owner-reported, 30 December 2026 17:34Z)

`repack-release --run` on `main` d495d3de (PR 228 merged): new archive `b7bb3d5e…` in `workarea/create-release/20261229T230253Z-29357/repack-2/`; only `README.md` and `SHA256SUMS` changed, tape image unchanged; registry commit `39cb6d2e` on `main` (guide revision 3; `4dc4857c…` and `137ad8eb…` kept as superseded). `check-rel5-zip`: entries (12 files), sums, registry (archive, tape image and manifest equal), notices (5 files equal to the frozen commit `7630ffc4`) and guide **PASS**; privacy **REVIEW** (the line above). `publish-release --prepare` rendered `workarea/rel5/0.2.0-rc1-release-notes.md` and printed the values above. Repack-1 and the original zip stay untouched on the bench and are never published.

## The owner's steps after merging this record

1. `cd ~/Source/Repos/BCPL-for-MVS && git switch main && git pull --ff-only origin main && tools/distribution/publish-release --prepare && tools/distribution/publish-release --tag; echo "RC=$?"`. The tag step shows the commit, asks one upper-case Y, pushes the annotated tag, then prints the release page link, the zip's Windows path and the notes to paste.
2. On the GitHub release page for the existing tag: title as printed, paste the notes, attach the zip, tick pre-release, publish.
3. `tools/distribution/publish-release --verify`. It compares the release, asset name, size and GitHub's reported SHA-256 with the registry and prints the lifecycle lines to record. I record them in the registry and close REL.5 only on the owner's instruction.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): created.
