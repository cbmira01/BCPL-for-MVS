# BSL bench evidence kept before the clean rebuild

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; collected by the owner's bench script
`tools/checks/run-bsl4-keep-evidence` on the owner's direction (BSL.4 rule I6).

Small text files only (job summaries, submit logs, revision stamps) from the BSL.0 to BSL.4 bench run folders
(`workarea/bsl*`) and the regression coordinators' folders. `manifest.sha256` lists the SHA-256 and size of every file in those
folders, including the reports and any object or load-module content that is deliberately not committed (public
repository, redistribution rights unresolved), and of every other top-level entry of `workarea/`, so the clean rebuild
leaves a record of what it removed. The manifest is cumulative: a later collection keeps rows for folders the rebuild
deleted. Evidence the closure records already quote is not repeated here.
