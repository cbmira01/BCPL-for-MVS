# BSL.0 spike sources

Four small BCPL sources for the BSL.0 round A spike (`tools/checks/run-bsl0-spike`). They are test fixtures, not library
modules. The global numbers G!338 to G!340 are used **test-locally** to check the candidate numbers against the full runtime; this
is not an allocation (see the BSL.0 contract draft).

| Source | Section | Purpose |
| --- | --- | --- |
| `bslspka.bcpl` | BSLSPKA | exports BSLSPK1 (A+2B), BSLSPIKETWO (X squared), BSLSPIKETHR (X cubed); two names share their first 8 letters on purpose |
| `bslspkx.bcpl` | BSLSPKX | exports the same three numbers with other bodies, to provoke the duplicate-export rejection |
| `bslapp.bcpl` | BSLAPP | calls all three; prints `BSL0 SPIKE PASS` only if 26, 49 and 343 come back |
| `bslsel.bcpl` | BSLSEL | declares a BSL global but never calls it; linked without the module; prints `BSL0 SELECTIVE PASS` |
