# REL.5 — publication result, and closure of REL.5 and the Release milestone

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30. The publication results are owner-reported bench output and a public GitHub reading by the owner's tool.

**Status** — `0.2.0-rc1` (volume BC0007) was **published as a GitHub prerelease** on 30 December 2026 at 17:50:38Z and **verified**. **REL.5 and the Release milestone were CLOSED (qualified) by the owner on 30 December 2026 at 17:53:54Z** ("Close REL5 and the milestone"), with the qualifications below. The owner asked for no follow-up. This is not legal advice.

## Result (owner-reported)

| Step | Result |
| --- | --- |
| Second repack (`main` d495d3de) | `repack-2`, archive SHA-256 `b7bb3d5e…2dc0`, guide revision 3; only README.md and SHA256SUMS changed; tape unchanged; registry commit 39cb6d2e (earlier archives `4dc4857c…` and `137ad8eb…` kept as superseded and never published) |
| `check-rel5-zip` | 12 entries, sums, registry digests, five notices (equal to the frozen commit `7630ffc4`) and guide PASS; privacy REVIEW: the relative path `workarea/` in the manifest, accepted by the owner |
| Authorization | The owner's yes on a decision card, 17:34:42Z ([record](rel5-publication-authorization-20261230.md)) |
| Tag | `v0.2.0-rc1`, annotated, on `main` 217d2f83 (tag object `e507805d4a75…`), pushed by `publish-release --tag` |
| GitHub release | Pre-release, id 504309729, one asset `BCPL-0.2.0-rc1-BC0007.zip` (id 973166192, 471147 bytes) attached by the owner in the release page, URL https://github.com/cbmira01/BCPL-for-MVS/releases/tag/v0.2.0-rc1 |
| `publish-release --verify` | **PASSED**: pre-release flag, tag, asset name and GitHub's reported SHA-256 equal the registry's archive digest |

Recorded in this change: the registry lifecycle for `BCPL-0.2.0-rc1` (publication fields, tag commit and object, release and asset ids, `publication_authorized: true`), the README and the distribution and install guides' pointers to the new prerelease. The RC4 records are unchanged.

## REL.5 — CLOSED (qualified), 30 December 2026

REL.5's scope (rights position, release notes, tag, asset, last zip check, verification) is done. Qualifications (they stand as listed):

1. **Rights are unresolved.** Preserve-first; no blanket licence for the tape was found; no grant is claimed; whether derived items are derivative works is unsettled. The Cambridge compiler belongs to its rights holders (owner's statement). The release says so in the notes and the guide.
2. **The note to Martin Richards was not sent** (on hold by the owner, to be handled later). No published text says or implies he was contacted.
3. **Nobody has followed the guide by hand**, and the guide's text was never exercised by a person; the second install was scripted (REL.4 qualification 3).
4. **No one outside the project has installed it.** The second TK5 used the same image and host as the first (REL.4 qualification 1); no independent IPL.
5. **Origin list is partly the project's reading** (ICINT19, the derived library and object members, MR10 library, demonstrations and tests); the zip's frozen notices predate the native compiler and the Standard Library, so `THIRD-PARTY-NOTICES.md` on `main` still does not list them (decision H5, later PR, not yet done).
6. **One accepted privacy REVIEW:** the manifest holds the relative path `workarea/rel3-prepared/…`. The tape image's content was scanned as CP037 text only for patterns.
7. **A published prerelease can be withdrawn but not recalled:** copies already downloaded stay. The archive and all private evidence remain only in the owner's `workarea/`, not in Git.
8. **The GitHub release was created by hand** by the owner; the tools prepared, tagged and verified it but did not upload.

## Release milestone — CLOSED (qualified), 30 December 2026

Marches REL.0 to REL.5 are all closed (qualified). The milestone's goal, a rebuilt, verified, installable and published release candidate, is met for `0.2.0-rc1`. Nothing in the milestone's plan is open. Carried forward, not dropped (the owner has not asked for any of these):

- REL.3 and REL.4 qualifications stand (same long-lived bench; BC0006 consumed as integration evidence; NCCREB proved only in a NATIVE install; the recipient proof reads installed job bodies; no content audit beyond the manifest validator; evidence only in `workarea/`).
- No `1.0.0`: the version rule stands (suggested after an untouched-TK5 tape install by someone else and rights settled).
- Possible follow-ups, none opened: notices update on `main` (H5), the Richards note, a guide trial by a person outside the project, a fresh-TK5 (`--no-cache`) build, and the cleanup-milestone items still listed in its records.

The milestone's qualifications are the eight above plus the carried-forward REL.3 and REL.4 qualifications; closure converts none of them to unconditional acceptance.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded the owner's closure of REL.5 and the Release milestone (17:53:54Z), replacing the proposals.
