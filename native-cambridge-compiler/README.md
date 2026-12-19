# Native Cambridge Compiler — NCC candidate

The maintained static compiler sources and headers originate from
`richards-bcpltape/bcplib/bcpl/` at 19291526. The only initial source
change is removal of the single historical `NEEDS "$LOAD$"` from
`source/bcpl`, as already approved for the static compiler. All four
historical source containers and three compiler headers are preserved;
LIBHDR and BLIB belong under core-runtime/. Historical copyright and
redistribution qualifications remain unchanged.

`jcl/bcplstb.asm` is the approved additional-section table (nine
addresses) for the eventual compiler link. It is not the primary
section or Base Library. No CBRCOMP build, run, permanent dataset
allocation or installation follows from this source preparation.

`tests/ncc1/` holds first-run probes. The host-only preparation tool is
`tools/checks/prepare-ncc1-startup.py`. Generated JCL is private and
must not be submitted until the owner has separately authorized it.
