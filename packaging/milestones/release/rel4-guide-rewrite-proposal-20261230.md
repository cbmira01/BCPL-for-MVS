# REL.4 — proposal: rewrite the zip's guide (proposal only)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; nothing here is approved or applied. `create-release package()` and the BC0007 zip are unchanged.

**Status** — Proposal. The gaps come from rounds A to C ([walk-through](rel4-round-b-walkthrough-20261230.md), A1 to A14). The guide is `README.md` inside `BCPL-0.2.0-rc1-BC0007.zip`, written by `package()` in `tools/distribution/create-release`; the seven tape documents in DIST.DOCS (BT0003) are separate, shorter text and are part of the tape.

## Statements in the current guide that are out of date or unproven

| Current text | Problem | Proposed handling |
| --- | --- | --- |
| "The native jobs and the Standard Library sample are not covered by this archive; their proof from the installed copies is a separate record, and none is claimed here." | REL.3's recipient proof and REL.4 round C ran NCCRT, NCCAPP, NCCREB (NATIVE only) and SAMPJCL from the installed copies; the proof records are not in the zip. | State what was run and under which conditions (private bench, then an untouched TK5 container), and name the evidence by path as owner-held, not shipped. |
| "Three fresh namespaces passed installation; MR10 and COMBINED passed 80 functional cases total." | True, but it does not say where: the bench under HERC02, and a second container under HERC03. | Say both. |
| "Source rebuild from this tape alone, full record-byte identity and independent IPL are not claimed." | Still true and must stay. | Keep. Add: a TK5 build other than the local image was not tried. |
| "Mount the AWS read-only." | No command, unit or option (A4, A5). | Give the Hercules command and note that the drive unloads after each tape job (A14). |
| "Use BOOT.jcl to read BT0001, and BT2.jcl (adapt the destination, units and volume) to restore DIST.INST." | DIST.INST is restored once per profile namespace, and "destination" means both HLQ and SITE (A7, A8). | Say so, with the one line to change. |
| "Submit the selected tape-resident MR10, NATIVE or COMBINED member after reviewing HLQ, SITE, TU, DU and DV defaults (a native-layout member also names HLQ and SITE in its EDIT steps after //GO; change both places together)." | Hides a 4-, 10- or 14-step hand edit and does not say how to get the member out of the PDS (A9, A10, A11). | List the exact lines to change per profile and how to print or submit a member. |
| "Check zero return codes and TEST/EXP/RP/CODE against independent goldens." | No goldens or job names are given (A13). | Name the jobs and what a pass prints; say which ones need the goldens in the manifest. |
| "This is a private candidate, pending separate publication approval." | Still true. | Keep until the owner decides. |

## Proposed outline (text to be written after the owner chooses the route)

1. **What this is** — two compilers, a Standard Library, three install profiles; what has and has not been proved, with dates and where (A2).
2. **What you need** — a TK5 for MVS 3.8J with Hercules, a user that may allocate (the stock HERC03 and HERC04 worked), about 5656 free tracks on TSO002 or a volume you name, a way to submit jobs and read output (the card reader port and printer of a TK5; A1, A6, A12).
3. **Check the files** — `SHA256SUMS` and the AWS digest (A2).
4. **Mount the tape** — `devinit 480 <path> ro`, and why you must repeat it before each job that reads the tape (A4, A5, A14).
5. **Read BT0001** — `BOOT.jcl` behind your JOB card (A3).
6. **Restore the installer once per profile** — `BT2.jcl` with the destination `<HLQ>.BCPL.<SITE>.DIST.INST` (A7, A8).
7. **Choose a profile and install** — which of MR10, NATIVE and COMBINED to pick (A10), how to print the member (A9), the exact edits (A11).
8. **Check the result** — datasets, member counts, return codes, the jobs to run and what each prints (A13).
9. **Licence and status** — unchanged text.

## The choice left to the owner (plan item G5)

| | **A. Repack the zip, keep the tape** | **B. New candidate `0.2.0-rc2` on BC0008** |
| --- | --- | --- |
| What changes | Only `README.md`, `SHA256SUMS` and the archive. The AWS image, `BOOT.jcl`, `BT2.jcl`, the manifest and `VERIFICATION.json` stay byte-identical. | A new tape, new archive, new manifest and registry reservation. |
| Archive hash | **Changes** (a new `archive_sha256`). The AWS SHA-256 `0bc69bf2…` is unchanged. | New AWS and archive hashes. |
| Registry | A change to the BC0007 record: add the new archive hash and keep the old one as `superseded_archive_sha256`. `create-release` has no repack mode today, so this needs a small, tested tool change and the owner's Y. | A new candidate record. BC0007 stays as it is. |
| Version rule | The rc number is "a retry of the same planned contents"; contents are the same, so the name stays `0.2.0-rc1` (an owner decision: the archive bytes change). | Fits the rule if the tape changes; here it would not, which is the objection. |
| Cost | One offline change, no bench run beyond the guide trial. | A full tape run, three installs, 80 cases and the recipient proof again (roughly the REL.3 run), and a burned volume serial. |
| Limit | The seven DIST.DOCS documents on the tape keep their short text and the "see the evidence record" pointer. | Could fix those too. |

**Recommendation: A.** The install and the judges found no fault in the tape; every gap is in the instructions around it, and nothing has been published, so superseding the private archive costs nothing outside the owner's `workarea/`. If the owner wants the DIST.DOCS wording changed as well, that is the one thing that justifies B.

## Order of work, and what to do with `mvs-recipient`

Recommended: (1) the owner chooses A or B and approves the text; (2) offline, write the new guide (and for A a small repack tool with tests); (3) **try the new guide on `mvs-recipient`**, by the owner following only the new `README.md` as a recipient, using a different HLQ (for example HERC04) and fresh sites (for example R9xx), so the existing R8 installs are in no one's way; (4) record what still tripped; (5) only then tear the container down (round D). So `mvs-recipient` stays up until the guide trial is judged. A teardown first would mean recreating it with round A, which is cheap but costs another probe round. Round D's script is prepared separately and has not been handed over.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): the owner chose option A (repack) at 06:43Z and declined the guide trial at 06:45Z, so the order of work above is superseded; the text and tool are in [guide revision 2](rel4-guide-revision-2-20261230.md).
