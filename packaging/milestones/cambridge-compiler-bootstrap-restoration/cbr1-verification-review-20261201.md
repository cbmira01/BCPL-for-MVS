# CBR.1 — Verification review

CBR.1 remains open. The target results below combine the earlier private
MVS runs reported in the project conversations and the published
[fixed-capacity panels](../../../cambridge-compiler/tests/icint20/README.md).

| Completion contract | MVS jobs and result |
| --- | --- |
| X22 and signed X30 results | 1905–1920 include X22, −1 and −2147483648. Jobs 1921–1925 cover 0, 1, −2, 4096 and 2147483647. Zero maps to RC0 and the other results to RC8. |
| Unsupported instruction and malformed load | 1905–1920 include unsupported X0 and malformed byte, numeric, label and global cases. The fixed-capacity panel repeated these cases. |
| Critical execution bounds | 1926–1929 returned RC12 for OP1 store, OP6 frame, X35 APTOVEC and byte addressing. Job 1936 covered the byte boundary. |
| Loader limit | 1930 loaded 39,997 words and completed with four words free at the then-current 40,001-word capacity. Jobs 1931–1932 rejected overflow and insufficient startup frame reserve with LOAD RC12. |
| Representation and valid execution | 1933–1935 covered 255-byte packing, nested calls and successful APTOVEC. Jobs 1937–1939 covered STRING37, input conversion and recursion. Job 1940 printed a MAPSTORE frame above the old extent with local value 12345. |
| Recoverable missing DD | 1941 verified FINDINPUT returned zero for a missing DD and the program still read from SYSIN and completed RC0. |
| Controlled host failures | 1942 forced PROGVEC allocation failure and reported INITIALIZATION RC16. Jobs 1943–1944 forced CLOSE failure and reported CLEANUP RC16, exercising precedence with and without an application result. These jobs injected the return paths. |
| Fixed capacity | 2029–2048 matched all ten compiler sections at 60,000 words. Jobs 2050, 2052 and 2053–2068 repeated the tracked fixture panel. |
| MR10 and ICINT13 isolation | 2069–2080 passed the canonical ICINT19 panel at 40,001 words. Job 2081 preserved ICINT13 unsupported-X38 behavior with JES RC0, interpreted CODE=-1 and MAPSTORE D=38. |

The paired compiler jobs assembled and linked into temporary datasets,
read the existing BOOT_INTCODE(CAMBCOMP) with DISP=SHR and wrote assembler
to temporary CODE. The separate MR10 panel confirms independent execution
of the preserved interpreter and canonical ICLIB.

## Permanent ICINT20 regression at 60,000 words

The expanded panel at `f52fa78` passed all 42 cases on MVS in jobs 2083
and 2085–2125. Every reported completion matched its expected class, phase,
return code, result and reason. The run retained JES reports and private
decks in `workarea/icint20-panel-a7fd36x_`.

| Coverage | MVS jobs |
| --- | --- |
| Generated INTCODE, packing, relocation and signed returns | 2083, 2085–2096 |
| Unsupported instruction and invalid loader inputs | 2097–2106 |
| Valid APTOVEC, nested calls, 255-byte packing, recursion, STRING37 and missing-DD recovery | 2107–2113 |
| Critical bounds and high-frame MAPSTORE | 2114–2119 |
| Load with four words free, startup reserve failure and loader overflow | 2120–2122 |
| Injected allocation and CLOSE failures | 2123–2125 |

Run the permanent panel with `tools/checks/run-icint20-panel`. CBR.9
covers the full reconstruction and regression run, including the permanent
new tests. The panel currently has its own command.

## Acceptance recommendation

Recommend owner acceptance of CBR.1. The fixed-capacity MVS evidence
covers the independent INTCODE fixtures and all ten demoted Cambridge
compiler source sections. The MR10 regression and ICINT13 diagnostic probe
preserve their respective baselines. The host-failure jobs verify injected
failure paths. CBR.1 remains open pending owner acceptance, and CBR.2
remains unstarted.
