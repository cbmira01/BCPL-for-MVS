# REL.5 — opening record: rights and publication of 0.2.0-rc1

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; owner direction: "Guide text accepted. Open REL5, proceed" (30 December 2026 11:57Z). This is **not legal advice**.

**Status** — OPEN, offline stage only. Opened by the owner on 30 December 2026 11:57Z. **Nothing is tagged, published or sent to anyone**, and nothing here authorizes that: every outward step below needs the owner's separate yes. H1, the Richards note and the origins are **answered** (see "Owner answers"); H2 to H8 are proposals.

## Update, 30 December 2026 15:23Z: the first repack ran on the old guide

The owner ran `repack-release --run` on `main` 1154433, before PR 228 was merged. It wrote `repack-1` (archive SHA-256 `137ad8eb…`, guide revision 2 as it stood on `main`, still calling the release a "private candidate" and without the origin list), and `main` 3e6e498 recorded it, with `4dc4857c…` as superseded. Only README.md and SHA256SUMS differ from the original; the tape is unchanged (owner-reported output). **`repack-1` must not be published.** PR 228 therefore also lets `repack-release` repack again while the candidate is unpublished: a new `repack-N` folder, `guide_revision` counted up (3 next), every earlier digest kept in `superseded_archive_sha256`, earlier archives never touched. The second repack waits until H1 and the origin table are settled, so that it is the last. `check-rel5-zip` follows the registry's path, digest and guide revision.

## Owner answers (30 December 2026 15:26Z)

Cal's words: "Rights: publish as 0.1.0=rc4; hold off on note to Richards, I will address that later; The BSL, exteensions, coroutines, and assembler/jcl code is mine with assitance from Claude and ChatGPT. The Cambridge compiler belongs to their rights holders."

- **H1, route A, decided.** I read "publish as 0.1.0-rc4" as: publish as a prerelease with rights stated as unresolved, the way RC4 was. The version stays `0.2.0-rc1` (the coordinator read it the same way). **This is the route, not the go-ahead to publish**: tagging and publishing still need a separate yes.
- **Martin Richards: on hold.** The owner will deal with the note later. It is not known to have been sent. The guide and release notes do not say or imply that he was contacted, and do not state that no permission was sought (the frozen notices in the zip do, as before); "rights remain unresolved" covers it.
- **Origins.** BSL, System Extensions, coroutine support, and the assembler and JCL code are the owner's work, made with the assistance of Claude and ChatGPT. The Cambridge compiler belongs to its rights holders. The guide's origin list (H5) now marks those items "owner's statement" and credits the assistance. Items the owner did not name stay "project's reading": ICINT19 and the other derived library, object and runtime-object members, and the MR10 library, demonstrations and tests.

## Scope

REL.5 decides whether and how `0.2.0-rc1` (tape BC0007) goes out as a GitHub prerelease, as RC4 did, and records the rights position it goes out under. It does not change the tape, the candidate or the version. The repacked zip is the only thing that can be published; the original zip (archive SHA-256 `4dc4857c…`, guide revision 1) never is. The repack itself belongs to the REL.4 thread and is run by the owner (two upper-case Ys); REL.5 starts from its result.

## What the record already says (from sources)

- **Position.** `THIRD-PARTY-NOTICES.md` ("Rights position, recorded 13 December 2026") and `PUBLIC-RELEASE-AUDIT.md` (follow-up item 4): preserve-first. The tape material and everything derived from it is published as historical evidence under its authors' rights; MIT covers only the project's own contributions; no blanket licence was found and none is claimed; no permission has been sought; redistribution rights are unresolved. "Any future artifact that includes tape-derived material carries the same notices and the same qualification."
- **Provenance chain** (notices): Richards' transport tape, Ken Yap's tar, Robert Nordier's corrected `bcpltape`; Martin Richards' current BCPL page describes terms for a present-day distribution that "should not automatically be extended" to older tape files.
- **Precedent.** 0.1.0-rc4 went out 24 November 2026 as a GitHub prerelease (`v0.1.0-rc4`, release id 457049551, one zip asset) with the same unresolved position, after a publication authorization record. The owner attached the zip in the GitHub UI.
- **Already public.** The repository itself, with `richards-bcpltape/` in full and the eight byte-identical working copies, has been public since October 2026.

## What is in the zip, by origin

The zip (12 files, from `create-release` and the repack) holds: the AWS tape image, the manifest, `BOOT.jcl`, `BT2.jcl`, `VERIFICATION.json`, `README.md` (the guide), `SHA256SUMS`, and five notice files (`LICENSE.md`, `THIRD-PARTY-NOTICES.md`, `README.Nordier`, `README.orig.Yap`, `INDEX`). The notices are those of the frozen source commit and are unchanged on `main` since. The tape's 30 datasets, by what the repo records about their origin:

| Part (manifest datasets) | Origin | Basis | Confidence |
| --- | --- | --- | --- |
| `MR10KIT.SOURCE` SYNI, TRNI, CGI, BLIBI | Byte-identical copies of tape files `mr10/bcplkit/*` | notices (hash comparison, 13 Dec) | Documented |
| `MR10KIT.ASM/OBJ/LOAD` ICINT19 | Project reconstruction "based closely on" the historical `icint`, with MVS changes | October audit text | Documented, but the current notices do not list it (see H5) |
| `MR10KIT.SOURCE(ICLIB)` | Project-side runtime support, not a tape copy | notices | Documented |
| `MR10KIT` library, demos, tests, JCL | Project-written, except the Richards factorial demo (RFACT) | October audit; tests audit says project-written | Documented, not line by line |
| `CAMBRIDG.SOURCE` (BCPL, SYN, TRN, CG, IOS, PM, MAKELIB, MAKEOBJ and others), `BOOT.SOURCE(BLIB)` | Historical Cambridge sources; the manifest marks the family `historical`, rights `unresolved`. SYN, TRN, MAKELIB, MAKEOBJ are byte-identical to tape files | manifest, notices | Documented |
| `CAMBRIDG.LIBRARY` (SYN, LEX, TRNA, TRNB demoted; CGA to CGE, BLIB, headers), `CAMBRIDG.OBJ(NCCLIB)`, `BOOT.OBJ(BLIB)` | Generated from historical sources by the project's tools | notices ("derivatives") | Documented for the demoted sections; the rest inferred |
| `CAMBRIDG.LOAD(CBRCOMP)` | The native compiler image, built by the project from historical Cambridge sources and project assembler | milestone records | Owner's statement: the Cambridge compiler belongs to its rights holders; notices do not name `CBRCOMP` |
| `NCC*` assembler, jobs, `BOOT.ASM/JCL`, coroutine support, `EXT.*` System Extensions | Project work (designed and written for this reconstruction) | project nomenclature, milestone records | Owner's statement (30 Dec): the owner's own work |
| `BSL.*` Standard Library | Project work, MIT; compiled by the native compiler | BSL milestone | Owner's statement (with Claude and ChatGPT assistance); not in the notices |
| `DIST.*`, boot and installer decks, guide | Project work | | Documented |

## What is really unresolved

1. **Whether anyone granted redistribution** of the 1984 transport-tape files. Not found, not asked.
2. **Where "derived" ends.** Whether the demoted snapshots, `CBRCOMP` and the interpreters are derivative works of the tape sources is a legal question the repo does not answer; the project treats them as derivatives, the conservative reading.
3. **Whether Martin Richards' present-day terms** (free for private and academic use, per the notices) bear on older files. The notices say they should not be extended automatically.
4. **Notice coverage.** The notices frozen into the zip do not name `CBRCOMP`, the native compiler, ICINT19 or the Standard Library. They state the general rule (everything derived is covered) but not the list.

What changes against RC4: the zip adds the **native compiler binary** and the **Standard Library** (project work). The historical sources it carries are the same families as RC4's and are already public in the repository. That is my reading of the manifests, not a legal conclusion.

## Decisions proposed (H1 to H8)

| ID | Decision | Recommendation |
| --- | --- | --- |
| H1 | **DECIDED: A.** **Rights route.** (A) Publish as a prerelease with rights stated as unresolved, as RC4 did. (B) Ask Martin Richards first and hold until he answers. (C) Hold back: leave the tape private and publish nothing. | **A.** It is the recorded position, matches RC4, adds little historical exposure over what the public repository and RC4 already carry, and a prerelease can be edited or removed. Its cost: copies may persist after removal, and the questions in the previous section stay open. B is the careful choice if you want the note answered first; silence is not consent, so B could wait indefinitely. C protects nothing the public repo does not already show. You can also send the note after publishing. |
| H2 | **Guide wording before the repack.** The accepted guide calls the release a "private candidate … not published" in its first and last paragraphs, which would be false in a published zip. A repack can run only once, so this must change before it runs. | **Done in this PR:** both sentences now say "release candidate (prerelease)" and no warranty or final-release claim. The wording is the only change to the guide. Merge this before running the repack, or the old text is what gets published. |
| H3 | **What is published.** One asset, `BCPL-0.2.0-rc1-BC0007.zip`, the repacked one. Prerelease, tag `v0.2.0-rc1`, target the `main` commit that records the repack in the registry (as RC4's tag also differed from its frozen source). Title as RC4: "Cambridge BCPL Programming System for MVS 3.8J — 0.2.0-rc1". | Yes. |
| H4 | **Release notes.** [Draft](../../distribution/publication/0.2.0-rc1-RELEASE-NOTES.md), in RC4's form: included, verification, not claimed, install, copyright, identity. | Review the text; it fills two digests from the registry after the repack. |
| H5 | **Notice coverage.** The zip's own notices are frozen (byte-identical to the frozen commit and the tape's text) and a second repack is refused, so the published zip itself must name the derived parts. **Cleaner and safer: a new subsection "Origin of the parts" in section 10 of the guide**, which the repack already replaces; the five notice files, the repack tool's byte-identical check and `check-rel5-zip` stay unchanged. Inferred origins are marked "project's reading" until you confirm them. Also add the same list to `THIRD-PARTY-NOTICES.md` on `main` in a later PR. | **Done in the guide (this PR); `main` notices later.** Confirm or correct the origin table; I then drop the "project's reading" marks that you confirm (before the repack runs). |
| H6 | **Last check.** `tools/checks/check-rel5-zip` (read-only, offline, added here) checks the repacked zip: the 12 entries, `SHA256SUMS`, archive, tape and manifest digests against the registry, the notices against the frozen commit, the guide, and a privacy scan (e-mail, home and workarea paths, passwords) of the text files and the CP037-decoded tape. Run on the bench after the repack; a REVIEW line needs your look. | Yes. |
| H7 | **Mechanism.** The zip exists only on the bench and the owner attached RC4's in the GitHub UI. New: `tools/distribution/publish-release` (in this PR, tested offline with a stub GitHub and a throwaway repo): `--prepare` (gates, runs `check-rel5-zip`, renders the notes with the archive digest, prints the exact UI steps; publishes nothing), `--tag` (needs an authorization record on main that names the registry's archive digest, then one upper-case Y; pushes an annotated tag on origin/main), `--verify` (reads the public release and compares asset name, size, pre-release flag and GitHub's reported SHA-256 with the registry, and prints the lifecycle lines to record). It never uploads or creates the release; you do that in the UI. | Yes. |
| H8 | **After publication.** Record the release id, asset id, tag commit and digests in the registry as for RC4; REL.5 closes only on your instruction. | Yes. |

## Not decided here

- **The note to Martin Richards.** On hold by the owner's decision (see "Owner answers"). Publicity material stays out of the repo.
- **Final `0.2.0` or `1.0.0`.** Not in scope (version rule stands).

## Order of work (H1 A)

1. Merge this PR (guide, notes, check script, publish script, REL.4 round D record).
2. Run `tools/distribution/repack-release --run` (two Ys; writes `repack-2`, guide revision 3). This must be the last repack.
3. Run `tools/checks/check-rel5-zip` and `publish-release --prepare`; paste the output. REVIEW lines need your look.
4. You say yes to publication; I write the authorization record (naming the archive digest) in a PR; you merge it.
5. `publish-release --tag`, then the GitHub release by hand (steps printed by `--prepare`), then `publish-release --verify`; I record the result in the registry and the milestone.

## Agent-side checks

`publish-release` has five unit tests (notes rendering, gate refusals, authorization and a real tag push in a throwaway repo, a repack voiding the authorization, verify against a stub GitHub); `repack-release` has 7 more tests, including a first-then-second repack and the registry edit on `main`'s real registry text. `check-rel5-zip` has five unit tests on a synthetic archive (clean pass, private wording, registry mismatch plus extra entry, changed notice, privacy hits); the existing `repack-release` tests still pass. The real zip was not available to this session.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded that the first repack ran on the old guide; `repack-release` allows a repack while unpublished.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded the owner's answers on H1, the Richards note and the origins; added `publish-release`; guide origin list updated.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): H5 changed at the coordinator's request: the derived-parts list goes into the guide (section 10), not only `main`.
