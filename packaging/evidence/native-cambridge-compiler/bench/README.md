# NCC bench evidence kept before the clean rebuild

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-24; collected by the owner's bench script
`tools/checks/run-ncc5-keep-evidence` on the owner's direction.

Small text files only (job summaries, submit logs, revision stamps) from the NCC.2 to NCC.5 bench run folders.
`manifest.sha256` lists the SHA-256 and size of every file in those folders, including the reports and any
object or load-module content that is deliberately not committed (public repository, redistribution rights
unresolved). Evidence the closure records already quote is not repeated here.

Every other top-level entry of `workarea/` is also hashed, so the clean rebuild leaves a record of what it removed.
The NCC.1 records ask to retain their workareas for `--replay`; the owner decided on 2026-12-24 to hash them and
accept the loss, so NCC.1 replay now means re-running at the revision each record names.

The manifest is cumulative. A later collection (25 December, after the clean rebuild and the final regression runs) adds its
rows to the earlier ones and, for the same path, keeps the newer row, because folders the rebuild deleted can no longer be hashed
again. Rows are sorted by path.

## Revision notes
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): final summaries of the passing 017 to 021 runs added by the owner's script; manifest made cumulative.
