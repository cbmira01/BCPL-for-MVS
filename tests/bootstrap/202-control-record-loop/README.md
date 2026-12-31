# Regression 202 — stop by control record

Status: **PASSED on TK5** (owner-reported, 31 December 2026 17:52Z, `main`
708e1f8d, production profile, first compile; an earlier attempt that day
stopped with a runner RC 65 before any job ran, see the EM.3 decision
record). Only the production profile has run. The expected output was
computed by hand (each beat adds 1+2+...+1000 = 500500 to ACC, so four beats
give 2002000); the MVS run confirmed it.

Part 1 opens DD BCPIN, reads one character and closes it with ENDREAD,
three times. Each reopen restarts at the first record (the policy tested by
098), so each poll sees `R`. This stands in for the started-task probe,
which opened, read and closed DD EMCTL at every beat.

Part 2 keeps DD BCPINB open and reads one control record per beat: RUN
carries on, a record starting with S ends the loop. The records are
RUN, RUN, RUN, STOP, RUN; the fifth is never read. The loop would give up
after ten beats in any case, so a broken reader cannot run for long.

What this does not test: that a data set changed by another job reaches a
running task. The started task showed that by hand (EM.2 results); a batch
case cannot change its own in-stream data. The started task itself stays a
demonstration.
