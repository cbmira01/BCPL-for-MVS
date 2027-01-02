# How Hercules keeps the guest's time: a reading of its documentation and source

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2027-01-02; owner direction: "make sure you get an overview of Hercules documentation, to find out how the System/370 emulator handles time base" (2 January 2027 12:11Z)

**Status** — **Agent source reading. Nothing here has run.** Evidence class: reading of public Hercules text. It answers nothing in the MVS Clock milestone on its own; it says what to look for and what to expect (rules K4 and K5: each statement names its source, and what is not established is marked **[unverified]**).

## What was read, and what it is not

- **Read:** the SDL Hercules "Hyperion" source tree, branch `develop`, fetched as a tarball from `codeload.github.com` on 2 January 2027 at about 12:12Z (the tarball carries no commit id, so none is recorded). Files: `html/hercconf.html` (configuration reference), `clock.c`, `clock.h`, `timer.c`, `hscpufun.c` (`clocks`, `timerint`), `hsccmd.c` (`toddrag`, `tzoffset`, `yroffset`, `sysepoch`), `cmdtab.h` (command help), `logger.c`, `hscutl.c` (`FormatTIMEVAL`) and `html/hercnew.html` (release history).
- **Not established: that TK5 runs this code.** TK5 ships its own Hercules build under `/tk5/hercules/linux/64/bin` (from the archive the `Dockerfile` downloads). Its version is **[unverified]**. The clock design below is old: `hercnew.html` lists "New sysepoch and tzoffset parameters" and "Set TOD clock in SCK instruction" among early changes and "Fix backward going TOD clock" later, so the outline very likely holds for any TK5 build; details such as `TIMERINT` ranges may differ. CK.1 prints `hercules --version` to settle this.
- **Not read:** IBM's MVS 3.8 manuals. The one attempt (bitsavers, for how `TIME` uses the clock) timed out from the cloud session. Everything about the MVS side is **[unverified]** below.
- There is no single Hercules manual page on time. The facts are spread over the configuration reference, command help and source comments, as listed.

## The time base, in seven statements

| # | Statement | Source | Status |
| --- | --- | --- | --- |
| 1 | The guest's TOD clock is **derived from the host's real-time clock**, read with `clock_gettime(CLOCK_REALTIME)`. A source comment says a monotonic clock would be preferable but "host sleep/hibernate destroys consistent monotonic clock". The emulator has no oscillator of its own: the header says the emulated clock "is based on the host clock, adjusted by means of an offset and a steering rate". | `clock.c` (`host_ETOD`), `clock.h` | Read in source |
| 2 | The host time (1970 epoch) is turned into a TOD value (1900 epoch) with a fixed constant (`TOD_1970 = 0x7D91048BCA000000`), then an **epoch offset** `tod_epoch` is added. The offset is built from three configuration values: `SYSEPOCH` (1900 or 1960), `YROFFSET` (years) and **`TZOFFSET` (hhmm, hours and minutes converted to minutes)**. | `clock.c` (`configure_time`, `configure_tzoffset`, `configure_yroffset`), `hercconf.html` | Read in source |
| 3 | `TZOFFSET` is documented as "the hours and minutes by which the TOD clock will be offset from the current system time", default `0000` (GMT), negative west of Greenwich (`-0500` for US Eastern Standard Time). So **the guest's TOD reads host UTC plus `TZOFFSET`**, and there is no daylight-saving logic anywhere in this path: a fixed offset stays fixed through the seasons. `YROFFSET` moves the date by whole years; the documentation names -28 as a common choice for systems that are not year-2000 safe. | `hercconf.html`, `clock.c` | Read in source |
| 4 | The clock rate is the host's rate **unless steering is set**. `TODDRAG n.nn` scales it (2.0 halves the speed, 0.5 doubles it); the default is 1.0, which changes nothing. The code returns strictly increasing values (a "unique tick" rule), so two `STCK` reads never tie. | `hercconf.html`, `hsccmd.c` (`toddrag_cmd`), `clock.c` (`hw_adjust`) | Read in source |
| 5 | A timer thread refreshes the TOD clock, CPU timer and interval timer every `TIMERINT` microseconds (default 50 on a build without the transactional-execution facility; the documentation warns that some hosts round short intervals up). The guest also refreshes the clock when it executes `STCK`, so a `STCK` reading is not limited by `TIMERINT`. | `hercconf.html`, `timer.c`, `hscpufun.c`, `hercnew.html` ("TOD clock update to STCK") | Read in source |
| 6 | **The guest can move its own clock.** The `SCK` instruction sets the TOD clock, and Hercules stores the result as a change of the epoch offset. If TK5's IPL script or MVS itself executes `SCK` (for example through an operator date and time reply at IPL), the guest clock is then a fixed distance from the host clock set by that reply, not by `TZOFFSET` alone. | `clock.c` (`set_tod_clock`, `set_tod_epoch`), `hercnew.html` ("Set TOD clock in SCK instruction") | Read in source; whether TK5 does this is **[unverified]** |
| 7 | **The Hercules log time stamp is a different clock.** A log line's leading `HH:MM:SS` is not guest time. The logger takes `gettimeofday()` when it writes the line, converts it with the **host process's `localtime()`**, and prints the time-of-day part (`LOGOPT TIMESTAMP`, the default; a date part is printed only with `DATESTAMP`). Its zone is therefore the container's, and its moment is when the logger thread wrote the line, which can be a fraction of a second after MVS formed the message. | `logger.c` (`logger_logfile_timestamp`), `hscutl.c` (`FormatTIMEVAL`), `cmdtab.h` (`logopt`) | Read in source |

One more, about the 370 itself: the S/370 **interval timer** (storage location 80) counts 76,800 steps per second, about 13.02 µs a step (comment in `clocks_cmd`). It is a separate mechanism from the TOD clock and gives MVS its time-slice interrupts; wall-clock time comes from `STCK`. That `TIME` in MVS 3.8 is built from `STCK` and not from the interval timer is the usual arrangement but is **[unverified]** here.

## Correction after CK.1 round A (2 January 2027, owner-reported)

Two expectations below were **wrong or incomplete** and are kept as written so the history shows it: the "+1 hour" is **not** a Hercules `TZOFFSET` (`tk5.cnf` sets `TZOFFSET +0000`, and `clocks` shows the guest TOD equal to host UTC with offset 0); it is MVS's own local-time zone (`D T`: LOCAL one hour ahead of UTC). And the TK5 Hercules is **4.9.1.0-SDL**, the Hyperion family read here. See the [round A results](ck1-round-a-results-20270102.md).

## What follows for the five owner questions (expectations to test, not answers)

| Q | What the reading suggests | What would refute it |
| --- | --- | --- |
| Q1 bootup | At IPL the TOD clock already reads host UTC + `TZOFFSET` (+ year offset), with no guest action. Whether MVS or the IPL script then resets it with `SCK` is the open part. | `ipl.rc` or the IPL console dialogue sets the date and time. |
| Q2 time base | The base is the host real-time clock. A "+1 hour" is a `TZOFFSET +0100` in `tk5.cnf` (or a guest `SCK` that equals one), fixed through the year. | `clocks` shows an offset of something other than one hour, or the offset changes between winter and summer. |
| Q3 advance | The guest runs at the host rate by construction (drag 1.0), follows host steps (NTP, WSL clock corrections), and after a pause or host sleep it jumps forward to catch up, because it reads the host clock and not a counter. | Paired readings across a deliberate pause show guest time standing still. |
| Q4 accuracy | Guest minus host is constant: the offset and nothing else. The only error sources are the host's own clock, `TODDRAG`, and the timestamp granularity. Any drift of guest against host would mean `TODDRAG` is not 1.0 or the guest re-set its clock. | A growing guest-minus-host difference over hours. |
| Q5 two clocks | The first time is host-side, container-local time at the moment the logger wrote the line; the second is the MVS console time. They differ by `TZOFFSET` (plus or minus the zone of the container) and by the small delay between message creation and log write, about a second at most, which also explains lines that differ by `3599` and others by `3600` seconds in the samples the owner pasted. | A spread of several seconds, or a spread that drifts. |

## What CK.1 looks at, because of this reading

1. `tk5.cnf`: the lines `TZOFFSET`, `YROFFSET`, `SYSEPOCH`, `TODDRAG`, `TIMERINT`, `LOGOPT` and any `OSTAILOR`, `LPARNUM` or `CLOCKVAL` statement.
2. `ipl.rc` and `tk5.parm`: anything that answers an operator prompt about date or time, or issues `SET`, `tzoffset`, `sysepoch`, `yroffset`.
3. The running Hercules: the `clocks` command shows the TOD value, the hardware clock, the **epoch offset ("off")** and the timers; `toddrag` and `timerint` with no operand show their current values. `tzoffset`, `yroffset` and `sysepoch` take an operand and have no display form in this source, so the offset is read from `clocks`. Each of these five display commands is sent through `tools/mvs/mvs-console`, which classes them as operational and needs `--yes`.
4. The container's own time zone (the zone of the log stamp), and the host's.
5. The MVS operator command `D T`, which displays the MVS date and time; its log line carries both stamps at one event.

## Limits of this reading

- The Hercules source read is the development branch, not the TK5 binary.
- No MVS manual was read (see above). How `TIME`, the time-zone constant in the communications vector table, and the IPL dialogue treat the TOD clock in MVS 3.8 is open, and is what the IPL excerpt of the log in CK.1 is for.
- Nothing was run; no statement is a test result.

## Revision notes

- 2027-01-02 — Claude Code (Claude Sonnet 5.5): record written.
- 2027-01-02 — Claude Code (Claude Sonnet 5.5): added the correction after CK.1 round A; the text above is unchanged.
