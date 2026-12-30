# Third-party notices and provenance

The MIT license in this repository covers original project work unless a file says otherwise. It does **not** relicense historical BCPL material or external software used by the build and test environment.

## Historical BCPL transport tape

`richards-bcpltape/` is third-party archival material associated with Martin Richards' BCPL system.

The provenance retained with the archive is:

- Martin Richards' "transport" tape is the original source described by the surviving archive notes;
- Ken Yap made an early tar archive available;
- Robert Nordier corrected character-mapping problems, assigned descriptive filenames, organized the files, and published the result as `bcpltape`;
- Nordier's account is retained verbatim as `richards-bcpltape/README.Nordier`;
- Yap's earlier note is retained verbatim as `richards-bcpltape/README.orig.Yap`;
- `richards-bcpltape/INDEX` records the mapping from the original numbered tape entries to the curated paths.

Nordier publicly distributes `bcpltape`, and Martin Richards' archive and the Computer History Museum Software Preservation Group identify the same material as part of the historical BCPL collection. That establishes a strong provenance trail. It does not, by itself, create a new open-source license.

No blanket conventional open-source license for every historical tape file was located during the October 2026 public-release audit. The historical files therefore remain the work of their respective authors and rights holders. The project's MIT license must not be read as applying to them.

Martin Richards' current BCPL page describes terms for a present-day BCPL distribution. Those terms should not automatically be extended to unrelated or older files on the transport tape.

## Rights position (recorded 13 December 2026)

The project keeps its preserve-first position. The tape material and everything derived from it (the byte-identical copies, demoted snapshots, reconstructed interpreters and compiler images built from them) is published as historical evidence with provenance, under the rights of its original authors. The MIT license covers only the project's own contributions. Public archival availability is provenance evidence, not a grant. No blanket license was found and none is claimed. No permission has been sought from rights holders, historical redistribution rights remain unresolved, and this is not legal advice. Any future artifact that includes tape-derived material carries the same notices and qualification. See `PUBLIC-RELEASE-AUDIT.md` for the audit trail.

## Historical working copies in project directories

Several project files are byte-for-byte copies of files in `richards-bcpltape/`. They retain the provenance and rights status of the historical files. The 13 December 2026 audit refresh compared every tracked file against the tape files and found exactly these pairs:

| Project path | Historical source |
| --- | --- |
| `mr10-kit-compiler/source/blibi.int` | `richards-bcpltape/mr10/bcplkit/blibi` |
| `mr10-kit-compiler/source/cgi.int` | `richards-bcpltape/mr10/bcplkit/cgi` |
| `mr10-kit-compiler/source/syni.int` | `richards-bcpltape/mr10/bcplkit/syni` |
| `mr10-kit-compiler/source/trni.int` | `richards-bcpltape/mr10/bcplkit/trni` |
| `bootstrap-toolchain/bootstrap-cambridge/source/syn` | `richards-bcpltape/bcplib/bcpl/syn` |
| `bootstrap-toolchain/bootstrap-cambridge/source/trn` | `richards-bcpltape/bcplib/bcpl/trn` |
| `cambridge-compiler/jcl/makelib.jcl` | `richards-bcpltape/bcplib/jcl/makelib` |
| `cambridge-compiler/jcl/makeobj.jcl` | `richards-bcpltape/bcplib/jcl/makeobj` |

(The October 2026 audit listed the first four under the earlier path `intcode/`, which no longer exists.)

`mr10-kit-compiler/source/iclib.int` is project-side runtime support for the hosted interpreter and is not one of those byte-for-byte tape copies.

## Derivatives of historical Cambridge sources

These are project-generated or project-adapted works with historical provenance. The MIT license covers only the project's own changes, not the underlying historical material:

- `bootstrap-toolchain/bootstrap-cambridge/demoted/` (`syn`, `lex`, `trna`, `trnb`) are tracked snapshots produced by `make-demoted.py` from the Cambridge `SYN`/`TRN` sources.
- The restored compiler images (`RSTCOMP`, `ICINT20G`) and the other demoted sections (`BCPL`, `BLIB`, `CGA`–`CGE`) are generated on the build host from the sources above and the historical master/code-generator sources. They are build products and are not committed.
- `cambridge-compiler/source/iclib.int` is a candidate derived from the MR10 `iclib.int`.

## Origin of the parts (updated 30 December 2026)

This section is newer than the `0.2.0-rc1` prerelease. The archive and tape of that release carry the earlier notices, frozen at commit `7630ffc4`, which do not name the native compiler or the Standard Library. This section gives the same classification as "Origin of the parts" in the `0.2.0-rc1` guide. It changes no rights position and grants nothing. "(documented)" means the project's notices or audit record it. "(owner's statement)" means the project owner stated it on 30 December 2026. "(project's reading)" means the project's own classification, which nobody outside the project has confirmed.

- **Historical, byte-identical copies of files from Martin Richards' transport tape (documented):** the eight pairs in the table above.
- **Other historical Cambridge sources (documented):** the Cambridge compiler sources and the historical Base Library (`BLIB`) taken from the tape.
- **The Cambridge compiler, which belongs to its rights holders (owner's statement):** the native compiler `CBRCOMP` (built by the project from the historical Cambridge sources, see `native-cambridge-compiler/`), together with those sources.
- **Derived from historical material (project's reading, except where marked):** the `ICINT19` interpreter source, object and load module (a reconstruction closely based on the historical `icint`, documented); the demoted compiler sections and the other members of the compiler libraries; the object libraries built from them.
- **The project owner's own work, MIT (owner's statement):** the BCPL Standard Library (`bcpl-standard-library/`), the System Extensions (`system-extensions/`), the Coroutine Support Library, and the assembler and JCL code (including the `NCC*` and `BOOT` assembler and jobs and the installer). Written by the owner with the assistance of Claude (Anthropic) and ChatGPT (OpenAI).
- **Not individually confirmed (project's reading):** the MR10 library, demonstrations and tests are the project's own, except the Richards factorial demonstration `RFACT`, which is historical; the documents are the project's own.

Whether the derived items are derivative works, and whether any of this may be redistributed, is not settled. The rights position above stands unchanged: preserve-first, rights unresolved, no new grant. This is not legal advice.

## Hercules

The project uses [Hercules](https://github.com/SDL-Hercules-390/hyperion), originally created by Roger Bowler and maintained by its contributors. Hercules has its own copyright and license terms. Those terms are not replaced by this repository's MIT license.

## MVS Turnkey 5 / TK5

The Docker environment downloads [MVS Turnkey 5 (TK5)](https://www.prince-webdesign.nl/tk5). TK5 contains IBM OS/VS2 MVS Release 3.8J and software from multiple contributors and projects. The archive and DASD images are not committed to this repository, but they are present in a locally built container image.

This repository does not grant rights to TK5 or its contents.

## Ubuntu and packaged software

The container uses the Ubuntu Official Image and distribution packages. Ubuntu and those packages retain their respective licenses and notices.

## Related container work

The container setup was informed by public Hercules/TK projects including `tk5-hercules` by Joerg Schultze-Lutter and `tk4-hercules` by Ken Godoy / skunklabz. The repository does not claim authorship of those projects.

## AI assistance

ChatGPT (Codex) and Claude have been used during parts of the reconstruction for research, code review, drafting, and editing. Since December 2026 agent-assisted commits carry `Agent:` and `Co-Authored-By:` trailers (see `AGENTS.md`); earlier commits are not marked and their history has not been rewritten. The checked-in work has been selected and revised as part of the project; AI assistance is not a provenance claim for the historical material.

## Revision notes

- 30 December 2026 — Claude Code (Claude Sonnet 5.5): added "Origin of the parts (updated 30 December 2026)"; owner statements as recorded in the project thread that day; earlier text unchanged.
