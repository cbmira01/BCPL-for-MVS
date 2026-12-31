# Regression 201 — conversation loop (CONVERSE)

Status: PENDING TK5. The expected output below was worked out by hand and
by a short script that does not share code with the program; it has not
been compared with an MVS run. The source has never been compiled.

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

Not covered: terminal folding of typed text, the screen, attention keys.
Those need a person at a terminal.
