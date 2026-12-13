# Public-release audit

Audit date: 4 October 2026. Refreshed 13 December 2026 (see [Refresh](#refresh-13-december-2026) below; the original findings are unchanged).

**Prepared by** — Claude Code (Claude Sonnet 5.5), 13 December 2026 (refresh); owner direction: audit-only refresh, no bench work, no new release candidate

This note records the repository review performed before changing the GitHub repository from private to public. It is a release checklist, not a warranty or legal opinion.

## Credentials and private data

The checked-in tree was reviewed for common credential material and private configuration. No private key, API-key file, `.env` file, or checked-in `config/dspal.local.yaml` was found.

The Git history for the intended local secret paths was also checked through GitHub's commit-history API:

- `.env` has no commits;
- `config/dspal.local.yaml` has no commits;
- `id_rsa` has no commits.

The commits that introduced `dspal` batch authentication were inspected. They introduced `batch_password: null`, password redaction, and the documented placeholder `YOURPASS`; no real password was found in those changes.

The repository currently has only the `main` branch. No additional public branch tip was found that would expose a different tree.

One privacy item remains by design: ordinary Git author/committer metadata contains the author's email address. Making the repository public also makes historical commit metadata public. Removing or replacing that metadata would require a history rewrite and is a separate decision from secret removal.

### Audit limitation

The review covered the complete reachable `main` history for known secret-bearing paths, the authentication-related diffs, branch state, and common credential patterns visible through the repository interfaces available during this audit. It was not a byte-for-byte entropy scan of every historical blob. As an additional mechanical check before or immediately after publication, a local clone should be scanned with a dedicated history scanner such as `gitleaks` or `trufflehog` against all revisions.

No known credential requires rotation as a result of this audit.

## Historical material and redistribution

`richards-bcpltape/` is a preserved historical collection, not original project code.

The provenance chain is well supported:

1. the files derive from Martin Richards' BCPL "transport" tape;
2. Ken Yap made a tar archive of the tape files available around the early 1990s;
3. Robert Nordier corrected character-mapping problems, assigned meaningful names, and organized the files;
4. Nordier publicly redistributes that archive as `bcpltape`;
5. Martin Richards' archive and the Computer History Museum Software Preservation Group both point to the Nordier-curated historical material.

What this audit did **not** find is a blanket conventional open-source license that clearly grants unrestricted redistribution of every file on the 1984 tape. That is not surprising for preserved software of this period. Martin Richards' current BCPL page describes a present-day machine-independent distribution as free for private and academic use; that statement should not be silently applied to every historical tape file.

Accordingly:

- the project's MIT license does not cover `richards-bcpltape/`;
- historical notices and provenance files must remain with the archive;
- public availability upstream is treated as provenance evidence, not as relicensing;
- anyone redistributing the historical material should make their own assessment of the applicable rights.

### Release decision: preserve first

The project has chosen to keep the historical tape payload in the public repository rather than remove it and replace it with a fetch step.

The reasons are archival and technical: the exact preserved snapshot is primary evidence for the reconstruction, its provenance is documented, and the same material has been intentionally preserved and made publicly available by established BCPL archival sources. The repository therefore publishes the historical material as historical material, with its provenance intact and without claiming that the project's MIT license applies to it.

This preservation-first decision resolves the release-policy question noted during the audit. It does not convert the historical files into MIT-licensed or otherwise newly licensed material.

## Imported artifacts

The following project files are imported or derived from historical material and are called out explicitly in `THIRD-PARTY-NOTICES.md`:

- `richards-bcpltape/**` — curated historical transport-tape material;
- `intcode/blibi.int` — byte-for-byte copy of `richards-bcpltape/mr10/bcplkit/blibi`;
- `intcode/cgi.int` — byte-for-byte copy of `richards-bcpltape/mr10/bcplkit/cgi`;
- `intcode/syni.int` — byte-for-byte copy of `richards-bcpltape/mr10/bcplkit/syni`;
- `intcode/trni.int` — byte-for-byte copy of `richards-bcpltape/mr10/bcplkit/trni`;
- the ICINT assembler line in `asm/` is a reconstruction based closely on `richards-bcpltape/mr10/bcplkit/icint`, with MVS-hosting changes documented in source and tests;
- the Richards factorial demonstration is retained as a historical/reconstruction example and is duplicated between the early compiler probe and the readable demo suite.

TK5 and Hercules are dependencies, not vendored source trees in this repository. The Docker build downloads TK5; built images therefore contain third-party material even though the TK5 archive is not committed here.

## Documentation review

All README files present at audit time were reviewed. Stale references to the abandoned Cambridge-first bootstrap direction and to a hypothetical new System/370 code generator were removed or corrected. Repetitive one-paragraph demo READMEs were consolidated into `suite/README.md`. Obsolete `pdspal`/early-`dspal` planning notes were removed from the current tree; their history remains in Git.

AI assistance is acknowledged briefly in `THIRD-PARTY-NOTICES.md`. Project documentation no longer uses lengthy process descriptions of AI drafting as a substitute for technical provenance.

## Refresh: 13 December 2026

Scope: an audit-only refresh by static inspection of `main` at `42721056` (after PR 96; PR 97, the milestone closure, was still open and is docs-only). It covers the 4,408-commit history and the tree. No bench work was done, no release candidate was built, and nothing was published. The sections above are retained as the 4 October record. This is a release checklist, not a warranty or legal opinion.

### What still holds

- **Credentials.** No `.env`, `id_rsa`, `*.pem`, `*.key` or `config/dspal.local.yaml` path appears anywhere in the history of any ref. A pattern scan of the current tree (private-key headers, AWS/GitHub/Slack token shapes, `password:`/`api_key:` assignments) found only the documented placeholders (`batch_password: null`, `YOURPASS`) and code that passes `redact_password=False` to the JOB-card helper, which is code, not a credential. The only added history touching `batch_password` since October is the 4 October documentation commit already reviewed. Only `main` and the open PR branch `claude/milestone-cbr-closure` exist on the remote.
- **Preserve-first.** `richards-bcpltape/` remains in the tree as preserved evidence (59 tracked files), with its provenance files. The October release decision is unchanged and so is the rights position: no blanket licence for the tape was found, and historical redistribution rights remain unresolved.
- **RC4.** Tag `v0.1.0-rc4` and its GitHub prerelease asset (`BCPL-0.1.0-rc4-BC0004.zip`) exist. The RC4 manifests, registry reservations, companion and release notes are frozen and carry the same unresolved-rights notice. Their statements that `CAMBCOMP` and a native compiler are not included are correct for RC4 and are intentionally unchanged.
- **Docker/TK5.** TK5 and Hercules are still downloaded at build time, not committed. No binary file was found in the tracked tree outside `richards-bcpltape/`; the largest tracked files are text.

### Corrections made by this refresh

- **`THIRD-PARTY-NOTICES.md` paths were stale.** It cited `intcode/` and `asm/`, which no longer exist after the repository reorganization. The four working copies now live in `mr10-kit-compiler/source/` and are still byte-for-byte identical to `richards-bcpltape/mr10/bcplkit/`. The notices now name the current paths.
- **Additional byte-identical copies of tape files** that the October notices did not list: `bootstrap-toolchain/bootstrap-cambridge/source/syn` and `trn` (from `richards-bcpltape/bcplib/bcpl/`), and `cambridge-compiler/jcl/makelib.jcl` and `makeobj.jcl` (from `richards-bcpltape/bcplib/jcl/`). A hash comparison of every tracked file against the 59 tape files found these eight identical pairs and no others.
- **Derivatives of historical source** not previously covered: the tracked `bootstrap-cambridge/demoted/` snapshots (generated from the Cambridge `SYN`, `TRN` and related sources by `make-demoted.py`), `cambridge-compiler/asm/icintv20.asm` (derived from ICINT19 and, through it, the historical ICINT), and `cambridge-compiler/source/iclib.int` (derived from the MR10 ICLIB). The restored compiler images (`RSTCOMP`, `ICINT20G`) are generated on the bench from these inputs and are not committed. They carry the provenance and rights status of their historical sources.
- **AI assistance and attribution.** The notice now records that agent-assisted commits carry `Agent:` and `Co-Authored-By` trailers (`AGENTS.md` section 9).

### Findings since October

- **Author metadata.** History now has 4,294 commits by the owner, 112 by `Claude` (committer/author `noreply@anthropic.com`), 2 by `Codex` (`codex@openai.com`) and one automation commit. The owner's personal email address remains in historical metadata as in October. No email address appears in the tracked tree apart from `test@example.invalid` and `git@github.com` strings.
- **Workflows.** Two GitHub Actions workflows now exist (`cbr0-dependency-audit.yml`, `dr5-offline-verification.yml`). Both use `permissions: contents: read`, pin actions by SHA and set `persist-credentials: false`; neither uses secrets or publishes anything.
- **Post-release cleanup (24 November).** The audit's `.gitkeep` and consumed-script retirements were carried out (54 files removed from the active tree, with history pinned). The only remaining `.gitkeep` files are the eight under `mvs-state/`, which keep the empty runtime directories and are intentional. The remaining legacy tape-production chain (22 `ta2-*` scripts under `packaging/distribution/create-tape/scripts/` and their dependents) is kept deliberately; retiring it is not part of this audit.
- **Third-party tests and fixtures.** The new tests and oracles under `tests/`, `cambridge-compiler/tests/` and `mr10-kit-compiler/tests/` are project-written, except the Richards factorial example already listed in October. No new third-party source was found by the hash comparison above; text provenance of every file was not reviewed line by line.
- **Documentation.** Current documentation describes `RSTCOMP` under `ICINT20G` and the retired `BOOTHOST` shim (PR 95 sweep). One long historical-detail paragraph in `docs/product/Reference-for-BCPL-Compilers.md` and the `ICLIB` paragraph in the runtime reference still describe the retired `CAMBCOMP`/`BOOTHOST` arrangement in the past-tense, DR.5-era context; they are accurate history but could mislead a reader and may be tidied separately. The RC4 data-set and compile notes (`packaging/distribution/docs/`) describe `CAMBCOMP` under `ICINT19` because they are frozen RC4 content.

### Limitations

- Static inspection only. No `gitleaks` or `trufflehog` scan was run (neither is installed in the audit environment), so the October recommendation to run a dedicated history scanner against all revisions still stands and is not discharged.
- The hash comparison finds byte-identical copies only. Edited copies or paraphrases of tape files would not be detected.
- Rights status of the tape is a legal question this audit cannot resolve.

### Tape artifact scope (owner direction, 13 December 2026)

For any future tape artifact the owner wants two compilers only: the MR10 Kit Compiler (with its interpreter `ICINT19`, as in RC4) and the eventual native Cambridge Compiler with its applications-oriented library. The bootstrap compiler is a repository-only object. That includes the interpreter `ICINT20G` (which exists to host the bootstrap compiler) and the restored compiler image `RSTCOMP`; neither is to be delivered on tape. No RC5 manifest is drafted. A tape release therefore waits on a future native-compiler milestone, and the open decisions below apply to it. This records a direction and does not change any approved manifest or frozen RC4 record.

### Open owner decisions (not acted on)

1. **Author email in history.** Recommendation: leave history alone. A rewrite would invalidate the RC4 tag and every recorded commit identifier in the evidence records, and the address is already public. Alternative: only mask it going forward with a GitHub noreply address.
2. **Legacy `ta2-*` tape-production chain.** Retire (with a pinned revision, as in November) or keep as the RC4 producer record.
3. **Historical redistribution rights.** Whether to seek written clarification from Martin Richards or the archive holders before any further release that includes tape-derived content, including the derivatives listed above.
4. **Mechanical history scan** with `gitleaks` or `trufflehog` before the next public release.
5. **Tidy** of the two stale documentation paragraphs noted above.

## Revision notes

- 13 December 2026 — Claude Code (Claude Sonnet 5.5): added the "Refresh: 13 December 2026" section (including the tape artifact scope direction) and this list; original text unchanged.
