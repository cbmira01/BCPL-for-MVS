# CBR.7 checking and counting probes

`counts.bcpl` is built by `tools/checks/run-cbr7-native` under the C, K, P, CK and CP generation options on both object-generation paths, plus an uninstrumented direct-path reference. The program prints the raw words at each procedure entry (STM, BAL, counter, frame size). The host compares them with values derived from the source (see the comment in the source), checks the BAL encodings (+20, +60, +80), requires equal frame words across builds, and requires controlled `STACK OVERFLOW` for the checked builds. `MAPSTORE` counts are reported but are not the oracle.

The runner derives two job-private candidates and changes nothing installed: a CG370 section set (profile `cbr7` in `tools/checks/cbr5-compiler.py`, which builds `#XAAAAAAAA` at run time) and a BCPLMAIN with the CBR.7 `CNTIMPL`, `STKCIMP` and `STKIMPL` (`tools/checks/cbr7_runtime.py`).

Offline: `tools/checks/run-cbr7-native --self-test` and `python3 tools/checks/cbr7_runtime.py`. On the bench: `tools/checks/run-cbr7-native --rebuild-cg370`, then `--replay <report dir>` to re-verify a saved report.

Round B (`tools/checks/run-cbr7-round-b`, direct path only): `wrap.bcpl` presets counters and checks wrap modulo 2^32 and the `MAPSTORE` readout per build; `frames.bcpl` rewrites a checked-entry frame word to test huge (`#X7FFFFFF0`, `#X40000000`), exact-limit (limit minus W, with -4 and +4) and malformed (zero, odd, negative) values. Malformed frames end in the form-failure return with step RC 36 and no output.
