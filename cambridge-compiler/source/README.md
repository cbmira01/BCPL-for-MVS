# ICINT20 interpreted library

`iclib.int` is the job-private Cambridge candidate derived from
`mr10-kit-compiler/source/iclib.int`. FINDPARM (G!39) returns a selectable
input stream backed by the packed PARMS string at G!45. It uses the
existing byte operation X36. SELECTINPUT, RDCH and ENDREAD handle its
private descriptor (-2) within ICLIB and delegate ordinary input to ICINT.

Labels 490, 491 and 492 hold the parameter cursor, selection flag and open
flag. FINDPARM leaves the selected input alone. Repeated calls while open
return the same descriptor and preserve position. After the last character,
RDCH returns one newline and then repeated EOF. ENDREAD on the parameter
stream allows the next FINDPARM to start at the beginning.

Run `tools/checks/run-icint20-findparm` from the checkout with MVS
available. It builds a BCPL probe through MR10, selects the candidate ICLIB
explicitly, and retains the private JCL and reports under workarea.
The two cases check text and empty parameters, stream switching, EOF
and reopening. The candidate UNRDCH (G!15) supports the parameter stream. Labels
493 through 495 hold its last result, seen flag and pending replay flag.
A fresh read consumes a pending replay before advancing the cursor.
An unread before the first read does nothing. Multiple unread calls
schedule one replay. Opening after closure clears the replay state.
The probe checks character and newline replay, EOF, a switch to SYSIN
with replay pending, and closure with replay pending. Ordinary DD
replay and bootstrap compiler shim retirement remain pending.
