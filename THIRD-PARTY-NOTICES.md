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