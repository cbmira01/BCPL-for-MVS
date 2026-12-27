# 074 — Historical BLIB WRITEO full-width octal

## Objective

Call the surviving historical `WRITEO(N)` (G!65) via the
persistent `HERC02.BCPL.OBJ(BLIB)` object member.
The source defines `WRITEO(N) BE WRITEOCT(N,11)`,
so the expected result is eleven octal digits, including leading zeroes.

`WRITEO(42)` must emit `00000000052`; delimiters make its
width visible. The test runs using the shared independent
application/runtime/BLIB object-link pathway, not a source combiner.

Expected exact output:

```text
>00000000052<
```

## Status

**PASS** — user-executed `tools/native/run-regression 74` on TK5 (2026-10-08), exact output `>00000000052<`; 1 PASS, 0 FAIL. Historical WRITEO executed via persistent BLIB object.

> **Note (Cleanup K.1, 2026-12-27).** `HERC02.BCPL.OBJ` was deleted in K.3. The registered run uses the managed `BOOT_OBJ` through the `OBJ` DD (`BCPL_RUNTIME_PDS` defaults to 1); only the legacy `BCPL_RUNTIME_PDS=0` mode read the old dataset. The description above is kept as the historical oracle.
