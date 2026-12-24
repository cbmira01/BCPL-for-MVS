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
