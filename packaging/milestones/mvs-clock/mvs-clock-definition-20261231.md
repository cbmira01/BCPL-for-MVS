# MVS Clock milestone — definition (not open)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-31; owner direction: define a milestone on the Hercules/MVS clock (how it is set at bootup, where its time base is, how it advances with respect to the host, its accuracy, and why two clocks appear in the Hercules log), and do not start it (31 December 2026 23:11Z)

**Status** — **OPENED by the owner on 2 January 2027 (12:10Z); see the [opening and CK.0 record](ck0-opening-20270102.md).** At definition time it read: **DEFINED, NOT OPEN.** This is a definition only. Nothing here has run on MVS, Hercules or Docker, and no bench script exists. Opening the milestone, and each bench round in it, needs the owner's separate yes. Source read at `main` 431f0d5. Every statement about how Hercules or TK5 behaves is a **question** or is marked **[unverified]**; the only established facts are the observations listed below, which are inferences from pasted output.

## Goal

Answer five owner questions about time on the bench, each with evidence and a reason, and write down what a BCPL program (for example through `TIMESVC`) can and cannot rely on:

1. **Bootup:** how is the MVS clock set when TK5 is IPLed?
2. **Time base:** where does its time come from (host clock, Hercules configuration, TK5 parameters, MVS settings, operator input)?
3. **Advance:** how does it advance with respect to the host system (same rate, drag, steps after a pause, behaviour when the container or host sleeps)?
4. **Accuracy:** how far from the host, and from true UTC, can it be, and how fast does it drift?
5. **Two clocks:** why does the Hercules log show two different times on one line?

The milestone describes and measures. It changes no runtime, registry, configuration or default. A change to a TK5 or Hercules setting is a separate owner decision, taken after the answers.

## Observations that prompted it (owner-pasted output, 31 December 2026; inferences, not tests)

| # | Observation | What it suggests | Status |
| --- | --- | --- | --- |
| O1 | A line in `mvs-state/log/3033.log` reads `16:48:07 /17.48.06 STC  274  $HASP100 EMBSTC ON STCINRDR`: two times on one line, one hour and about one second apart. | The first time is the Hercules log stamp (host side), the second is the MVS console stamp (guest side). They differ by one hour and about one second. | **Inference** |
| O2 | The round's output was posted at 16:48:39Z, so the first time looks like UTC and the MVS time like UTC+1. The owner's local time is America/New_York (UTC-5). | The container's local time is probably UTC and the MVS clock carries a +1 hour offset. | **Inference** |
| O3 | Job `EMDEL` (5967) was stamped `01 JAN 27 00.07.51` by MVS at about 23:08Z on 31 December. | MVS dates roll over one hour before UTC midnight and six hours before the owner's midnight. Job dates are therefore not UTC dates and not the owner's dates. | **Inference** |
| O4 | The roughly one-second difference in O1 is **not** explained by an offset of whole hours. | Possible causes: the two stamps are taken at slightly different moments, or the MVS clock has a small offset from the host clock. Not known which. | **Open question** |

## Where to look (likely places, none read yet)

- `docker/run-tk5.sh` (tracked): launches `hercules -n -f conf/tk5.cnf` under `/tk5`, sources `local_conf/tk5.parm` if present, sets `HERCULES_RC=scripts/ipl.rc`, and uses `date -u` only for log-file names. It sets no time zone and no clock option itself.
- `docker/compose.yaml` and `docker/Dockerfile` (tracked): no `TZ` setting and no `/etc/localtime` handling were found by grep. Whether the container's zone is UTC is **[unverified]**.
- `/tk5/conf/tk5.cnf`, `/tk5/scripts/ipl.rc`, `/tk5/local_conf/tk5.parm`: **not in the repository** (they come from the TK5 archive downloaded by the Dockerfile; `mvs-state/conf` and `mvs-state/local_conf` hold only `.gitkeep`). These hold the Hercules statements that bear on the clock. Candidates, named from Hercules documentation and **[unverified]** for this version: `TZOFFSET`, `YROFFSET`, `CLOCKVAL`, `TODDRAG`, `TIMERINT`, `LPARNUM`, `OSTAILOR`.
- The MVS side: the IPL dialogue and any automatic reply to the `SET DATE`/time prompts (TK5's unattended scripts, `SYS1.PARMLIB` members), and the time-zone constant that MVS uses when it converts the TOD clock for `TIME`. All **[unverified]**.
- The repository's own time access: BCPLTIME (`TIMESVC`, opcodes `STCK` and `TIME`, [milestone](../bcpltime/milestone-date-and-time-services.md)). It returns raw TOD words and the raw `TIME DEC` registers without interpretation, so it can show both clocks as MVS sees them. The T.0 record shows one raw `STCK` value; no conversion or comparison with the host was made.

## Questions, with the plan to answer each

| Q | Question | Plan |
| --- | --- | --- |
| Q1 | At IPL, is the guest TOD clock taken from the host clock, from a configured offset, or from an operator or script reply? | Read the three TK5 files above, and the IPL part of the console log of a fresh start. |
| Q2 | Is the "+1 hour" a Hercules `TZOFFSET`, an MVS time-zone constant, or a daylight/standard-time artefact? Is it fixed or does it follow the season? | Read the configuration; read the guest time-zone constant; compare against the host zone. |
| Q3 | Does the guest clock tick at host rate, or is there any drag or scaling? What happens to guest time while the container is paused, stopped or the host sleeps? | Paired readings of host `date -u` and guest `STCK`/`TIME` over a long run, and across a pause. |
| Q4 | What is the guest-minus-host difference at one moment, and how does it change over hours? Does the host's own clock-synchronisation (WSL, Docker Desktop) show through? | Same readings, with the host clock itself compared to a trusted source if available. |
| Q5 | Which program writes which time on a log line, and when? What explains the second in O1? | Read the Hercules log format and the console hardcopy format; take paired readings around a single operator command. |
| Q6 | Which dates and times do repository artefacts record (job stamps, evidence, test output), and which of them should be reported in UTC? | Sort the records into guest-time, host-time and owner-reported; write the rule down. |

## Marches (proposed)

| March | Content | Needs |
| --- | --- | --- |
| CK.0 | Offline: read every tracked file that bears on the clock (above), write the question list and a reading guide for the three untracked TK5 files, and prepare the measurement program (a short BCPL program using `TIMESVC`) and a host-side reader. No bench. | Owner opens the milestone. |
| CK.1 | One read-only bench round: print the three TK5 files and the IPL excerpt of the current log, run the measurement program once with a host `date -u` bracket. Answers Q1, Q2 and Q5 from evidence. | Owner's yes for the round. |
| CK.2 | One long observation round: periodic paired readings over many hours, and across a deliberate container pause. Answers Q3 and Q4. | Owner's yes for the round. |
| CK.3 | Results record, a short reference page (Diataxis: explanation plus how to read a log line) and the rule for dates in project records. Closure. | Owner's closure. |

## Rules (proposed)

| ID | Rule |
| --- | --- |
| K1 | Measure and describe first. No change to `tk5.cnf`, `ipl.rc`, `tk5.parm`, the container, the host clock or the MVS clock. |
| K2 | Read-only on MVS: no new datasets in production namespaces; any program runs from a job-private or candidate namespace. |
| K3 | Each bench round is one script and one reply, with the owner's separate yes; results are owner-reported and kept apart from agent-side checks. |
| K4 | Every time value in a result carries its source (host, Hercules log, MVS console, MVS job stamp, `STCK`, `TIME DEC`) and its zone or "unknown". |
| K5 | Statements about Hercules and TK5 are cited to the file or documentation they come from, or marked unverified. |
| K6 | Results use WORKS, WORKS WITH LIMITS, DOES NOT WORK, BLOCKED or NOT RUN for any test, and "answered" or "not answered" for each question. |

## Decisions for the owner (when the milestone is opened)

1. Open with rules K1 to K6 and marches CK.0 to CK.3. **Recommend yes**, when the owner is ready for it.
2. Whether any outcome may lead to a change of the bench's clock setting (a zone, an offset, a daylight-time habit). **Recommend** decide after CK.2, not now.
3. Whether the long observation (CK.2) may run unattended for a day. **Recommend** ask then.

## Out of scope

- Setting or changing any clock; calendar, scheduling or time-zone libraries (BCPLTIME is raw by design).
- Real-time accuracy claims about historical System/370 hardware.
- Measuring the wait or timer services of MVS (`STIMER`, `WAIT`), which the runtime does not use.

## Owner approval

- 31 December 2026 23:11Z: defined, not opened.
- 2 January 2027 12:10Z: opened ("Let's open MVS clock right now. What marches do you propose?"). Details in the [opening and CK.0 record](ck0-opening-20270102.md).

## Revision notes

- 2026-12-31 — Claude Code (Claude Sonnet 5.5): definition written; milestone not open.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): recorded the owner's opening; text above unchanged.
