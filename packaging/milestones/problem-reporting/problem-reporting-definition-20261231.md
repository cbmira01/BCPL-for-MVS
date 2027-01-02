# Problem Reporting milestone — definition (not open)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: work up proposals for problem reporting as a milestone of its own, and do not start it (31 December 2026 23:30Z)

**Status** — **SHELVED by the owner on 2 January 2027 (12:08Z); the definition stays.** It was written as **DEFINED, NOT OPEN.** A definition and proposal only. No issue template, contributor page or GitHub setting has been created or changed. Opening the milestone and each choice below needs the owner's separate yes. State read at `main` 22c50b1 through read-only API calls.

## Goal

Give an outsider one clear way to report a fault, ask for what the maintainer needs to reproduce it, and keep the upkeep small for a single maintainer.

## Where things stand (checked)

- The repository has Issues and Discussions turned on, no open issues, no forks.
- GitHub's community profile shows a README and a license only: **no contributing guide, no issue template, no pull-request template, no code of conduct.**
- The one maintainer is the owner. The rights position is unresolved and recorded as such; this milestone does not change it.

## What a report should include

A fault in this project is usually about a BCPL program, a compiler or a library on a particular MVS. A useful report names:

| Item | Why |
| --- | --- |
| Release (for example `0.2.0-rc1`) or `main` revision | Which objects and text. |
| Compiler: MR10 kit, native Cambridge (`CBRCOMP`), or bootstrap (repository-only) | Three environments behave differently (AGENTS.md section 1). |
| Execution mode: batch, TSO, started task | Modes differ. |
| TK5 version or image, and how it was started (Docker or other) | The target system. |
| Install route: tape zip, or built from source | |
| The smallest source or JCL that shows the fault | Reproduction. |
| Job output: return codes per step, the relevant SYSPRINT and console lines | Evidence. A pasted file or a link. |
| Expected and actual result | |
| Whether the report is a fault, a question, or a documentation error | Sorting. |

Job output can hold user ids, dataset names or site details; the form should ask reporters to remove what they do not want public. Copying the form's list into the contributor page keeps one source of truth.

## Options

| Option | What | Upkeep |
| --- | --- | --- |
| A | Free-form issues only (today). | None, but reports will often lack what is needed. |
| B | **Issue forms** (`.github/ISSUE_TEMPLATE/*.yml`): a bug-report form with the fields above, a docs-error form, and a chooser that points questions to Discussions. | Small: forms are written once. |
| C | B plus a short contributor page (`CONTRIBUTING.md`) saying how to report, what to expect, and what the project is. | Small. |
| D | C plus labels and a triage routine (new, needs-info, confirmed, fixed, duplicate, will-not-fix). | A few minutes per report. |

**Recommendation: C**, with the labels of D kept to a short list. Forms create no obligation to fix; the page should say so.

## Sorting and answering

- Triage rule (proposal): acknowledge within a stated best-effort window, or say there is none; ask for missing items once; label; close as answered, not reproducible, documentation fixed, or out of scope.
- Faults that are confirmed become a normal repository change (a branch and pull request, as AGENTS.md section 5 describes), a finding for the next milestone, or a documented limitation.
- The **upkeep** is the owner's time. With no issues so far, the expected load is **unknown**; the proposal keeps it small by promising little, by using forms that ask for the facts, and by using Discussions for questions. Whether an agent may draft replies for the owner to post is a **question**.

## Questions for the owner

| Q | Question |
| --- | --- |
| Q1 | Option B, C or D? |
| Q2 | **Are code contributions accepted at all?** Contributed code adds a licensing question on top of the unresolved rights position (who grants what, under which license). Choices: (a) reports only, no pull requests; (b) small fixes to documentation and tests only, with a stated license; (c) open to code. **Recommendation: (a) for now**, revisited when rights are settled. |
| Q3 | Is a response time promised, or "best effort, one maintainer"? **Recommendation:** best effort, stated. |
| Q4 | Should Discussions stay on for questions? Turning a setting on or off is the owner's step. |
| Q5 | Should the contributor page mention the rights position? **Recommendation:** only by pointing to the existing records; no new wording. |
| Q6 | May an agent draft replies for the owner's approval? |

## Marches (proposed)

| March | Content | Needs |
| --- | --- | --- |
| PR.0 | Offline: draft the bug-report and docs-error forms, the chooser, the contributor page and the label list; check the forms against GitHub's schema offline where possible. | Owner opens the milestone. |
| PR.1 | Pull request that adds the files; the owner merges and turns on labels or Discussions settings if wanted. | Owner merges and decides settings. |
| PR.2 | A trial report by the owner (filed and closed) to see the form work. | Owner's yes. |
| PR.3 | Results record and closure; Front Door links to the page. | Owner's closure. |

## Rules (proposed)

| ID | Rule |
| --- | --- |
| P1 | No GitHub setting is changed by an agent. |
| P2 | The pages restate the recorded rights position by link only. |
| P3 | No publicity material. |
| P4 | Forms ask for no secret or private material, and say so. |

## Out of scope

Support commitments, a mailing list, a security-disclosure process (a **question** for later if sensitive faults appear), and any change to licensing.

## Owner approval

- 2 January 2027 12:08Z: shelved ("let's shelve problem reporting and performance"). Not open. The definition is kept in the repository and may be taken up again on the owner's yes.

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): definition written; milestone not open.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): recorded the owner's shelving; text above unchanged.
