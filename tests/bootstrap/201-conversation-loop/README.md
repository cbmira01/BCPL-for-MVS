# Regression 201 — conversation loop (CONVERSE)

Status: **PASSED on TK5** (owner-reported, 31 December 2026 17:52Z, `main`
708e1f8d, production profile, first compile; an earlier attempt that day
stopped with a runner RC 65 before any job ran, see the EM.3 decision
record). Only the production profile has run. The expected output was worked
out by hand and by a short script that does not share code with the program;
the MVS run confirmed it.

CONVERSE is the one model program kept for the Execution Modes milestone
(EM.3). It prompts with `YOU?`, reads a line from DD BCPIN, answers with the
line in upper case, its length, its word count and the reversed text, and
ends on an empty line or end of data. The four input lines in
`input.records` cover a plain line, a double blank inside a line, digits and
punctuation, and a single character. A fifth line after the empty record is
never read.

The case checks, in batch, what the 3270 session showed by hand: prompts
that end in a newline, line input through BCPIN, and the program's own
upper-casing by table lookup (EBCDIC letters are not consecutive). Run from
a 3270 it is the demonstration of the how-to page
`docs/product/How-to-Run-BCPL-in-Other-MVS-Modes.md`.

The case is unattended: BCPIN is in-stream data and nothing needs a person.
The 3270 conversation is a one-time demonstration, by the owner's decision of
31 December 2026 22:41Z ("not an interactive test as part of a standing
regression test"); no regression run, suite or gate may require it.
Not covered here: terminal folding of typed text, the screen, attention
keys. Those can only be seen at a terminal and stay outside the panel.
