# Reference for the BCPL Standard Library (BSL)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; owner direction recorded in the [BSL.4 opening record](../../packaging/milestones/bcpl-standard-library/bsl4-opening-20261226.md) (rule I4, confirmed by the owner on 26 December 2026)

**Status** — Library built and tested on the project bench with the native Cambridge compiler, and shipped on the 0.2.0-rc1 tape (headers, sources, objects, the `SAMPJCL` sample and this manual; see the [release notes](../../packaging/distribution/publication/0.2.0-rc1-RELEASE-NOTES.md)). The BSL.4 milestone records state what was accepted. Coroutines and the library have not been tried together with the native compiler.

*Revision note, 2026-12-31: Claude Code (Claude Sonnet 5.5) corrected the status line, which still said the library was not part of any release.*

## 1. What the library is

The BCPL Standard Library (BSL) is an application-oriented library for the Cambridge BCPL system on MVS 3.8J: strings, integer conversion, integer mathematics and bit operations, word vector operations, sorting and searching, and three collections (a dynamic vector that is also the stack, a queue and a singly linked list). It adds **73 routines in six sections**. It is separate from the historical Base Library (BLIB), which it never renames or replaces, and from the compiler libraries.

| Section | Family | Routines | Global numbers | Header member(s) |
| --- | --- | --- | --- | --- |
| `BSLSTR` | strings | 12 | G!338 to G!349 | `BSLCHR` (source-level helpers), `BSLSTR` |
| `BSLCVT` | conversion | 8 | G!312 to G!319 | `BSLCVT` |
| `BSLMATH` | mathematics and bits | 16 | G!434 to G!449 | `BSLMATH` |
| `BSLARR` | word vectors | 10 | G!391 to G!400 | `BSLARR` |
| `BSLSORT` | sorting and searching | 8 | G!362 to G!369 | `BSLSORT` |
| `BSLCOLL` | collections | 19 | G!371 to G!389 | `BSLCOLL` |

The global numbers are the owner-approved family ranges in the [Global Number Registry](../../packaging/architecture/global-number-registry.md). A program that links a section gets that section's routines through those numbers; a program that does not link a section never refers to them.

## 2. Conventions that hold everywhere

- **Words are 32 bits.** Elements of vectors and collections are single words, interpreted by the caller.
- **Strings** are ordinary BCPL length-prefixed byte strings of 0 to 255 characters, characters numbered from 1, in EBCDIC (CP037). The letters are not contiguous in EBCDIC; use `ISUPPER`, `ISLOWER` and `TOUPPER` from `BSLCHR`, not range tests.
- **Result codes.** Routines that can fail set `RESULT2` just before they return: `BSLOK` (0), `BSLEMPTY` (1), `BSLINVAL` (2), `BSLOVFL` (3), `BSLNOMEM` (4). **Read `RESULT2` immediately after the call**; any other call may change it. Because 0 is also a legal result or element, a caller that can get 0 as a good answer must test `RESULT2`, not the value.
- **Writers take a capacity.** `STR*` writers and the `*TOA`, `ITOH`, `ITOB` writers take the destination capacity in characters and return `TRUE`, or `FALSE` with the destination left unchanged when the result does not fit. Storage for a destination of capacity `C` characters is at least `C/4 + 1` words.
- **Nothing stops the program.** No routine calls `STOP` or `FINISH`; errors come back as values and `RESULT2`.
- **Allocation is explicit.** Only `XVNEW`, `QNEW`, `LSTCONS` (and growth inside `XVPUSH` and `QPUT`) allocate, with `GETVEC`. The matching `XVFREE`, `QFREE`, `LSTFREE` release what the library allocated and nothing else. When `GETVEC` returns 0 the routine returns its failure value with `BSLNOMEM` and leaves the collection exactly as it was.
- **Handles are opaque** (`XV` and `Q`); a list node's layout is public (`L!0` the element, `L!1` the rest, 0 ends the list). The library does not detect a stale or doubly freed handle.
- **Vectors.** A vector is `V!0 .. V!(N-1)`; `N = 0` is legal; a negative `N` is `BSLINVAL` and nothing is read or written. Comparison is signed.
- **Sorting** is in place, by heapsort, and **not stable**.

## 3. Using the library on MVS

1. **Include the headers.** After `GET "LIBHDR"`, add `GET "HEADERS(BSLxxx)"` for each family you use. Several headers may be included together; the shared constants (`BSLOK` and the others) have the same names and values everywhere. `BSLCHR` is only source text (functions compiled into your program, no section).
2. **Provide the headers at compile time.** The `HEADERS` DD of the compile step is a partitioned data set with 80-byte records and 80-byte blocks that holds the members `BSLCHR`, `BSLSTR`, `BSLCVT`, `BSLMATH`, `BSLARR`, `BSLSORT` and `BSLCOLL`; the members are the files in `bcpl-standard-library/include/`.
3. **Compile the library sections you use** once, with the Cambridge compiler in application mode (`PARM='/'` for the direct path, or `PARM='/LN/'` followed by the IFOX00 assembler for the text path), each from its source in `bcpl-standard-library/src/` (`bslstr.bcpl`, `bslcvt.bcpl`, `bslmath.bcpl`, `bslarr.bcpl`, `bslsort.bcpl`, `bslcoll.bcpl`), and keep the object decks.
4. **Write the section address table.** The Cambridge runtime registers the exports of the sections listed in a small assembler table linked with your program, `BCPLSTB`. For a program that uses the sections `BSLSTR` and `BSLCVT` it is:

```
BCPLSTB  CSECT
         ENTRY BSECBEG,BSECEND
         EXTRN BSLSTR,BSLCVT
BSECBEG  DS    0F
         DC    A(BSLSTR)
         DC    A(BSLCVT)
BSECEND  EQU   *
         END   BCPLSTB
```

   List exactly the sections you link, once each (the host tool `tools/checks/bsl_table.py --sections BSLSTR,BSLCVT` prints the same text). Assemble it to an object deck with IFOX00. A section in the table that is not linked, or linked and not in the table, will not work; **two sections that export the same global number are rejected at start-up with return code 16**.
5. **Link** your program's object, the sections you use, the table object, and the Cambridge runtime objects (the same list the project's own test jobs use: `NCCLIB`, `NCCAPT`, `NCCIO`, `NCCMAIN`, `NCCSEC`, `NCCLEV` from the Cambridge object library, then `BCPLMEM`, `BCPLBYTE`, `BCPLRGS` and `BCPLREG` from the boot object library), with `PARM='NCAL,LIST,XREF,MAP'`, an `ENTRY` of your program's section name and `NAME` with `(R)`.
6. **Run** the load module. A sketch of the four steps, with `<...>` standing for your installation's own data set names, for a program `MYPROG` that uses `BSLSTR` and `BSLCVT` (object decks of the sections already exist in `<BSL.OBJ>`):

```
//COMP     EXEC PGM=CBRCOMP,REGION=1024K,TIME=(,10),PARM='/'
//STEPLIB  DD DSN=<CAMB.LOAD>,DISP=SHR
//SYSPRINT DD SYSOUT=*
//SYSIN    DD DSN=<YOUR.SOURCE>(MYPROG),DISP=SHR
//HEADERS  DD DSN=<BSL.HEADERS>,DISP=SHR
//LIBHDR   DD DSN=<CAMB.LIBHDR>,DISP=SHR
//SYSGO    DD DSN=&&OAPP,UNIT=SYSDA,SPACE=(TRK,(40,20)),
//             DCB=(DSORG=PS,RECFM=FB,LRECL=80,BLKSIZE=800),DISP=(NEW,PASS)
//TABLE    EXEC PGM=IFOX00,REGION=4000K,PARM='OBJECT,NODECK,NOLIST,NOXREF'
//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR
//SYSUT1   DD UNIT=SYSDA,SPACE=(1700,(2000,500))
//SYSUT2   DD UNIT=SYSDA,SPACE=(1700,(1000,200))
//SYSUT3   DD UNIT=SYSDA,SPACE=(1700,(1000,200))
//SYSPRINT DD SYSOUT=*
//SYSPUNCH DD DUMMY
//SYSGO    DD DSN=&&OTAB,UNIT=SYSDA,SPACE=(80,(500,100)),DISP=(NEW,PASS)
//SYSIN    DD DSN=<YOUR.SOURCE>(BCPLSTB),DISP=SHR
//LINK     EXEC PGM=IEWL,REGION=1024K,PARM='NCAL,LIST,XREF,MAP'
//OBJ      DD DSN=<CAMB.OBJ>,DISP=SHR
//BOOT     DD DSN=<BOOT.OBJ>,DISP=SHR
//BSL      DD DSN=<BSL.OBJ>,DISP=SHR
//SYSLIN   DD DSN=&&OAPP,DISP=(OLD,PASS)
//         DD DSN=&&OTAB,DISP=(OLD,PASS)
//         DD *
 INCLUDE BSL(BSLSTR)
 INCLUDE BSL(BSLCVT)
 INCLUDE OBJ(NCCLIB)
 INCLUDE OBJ(NCCAPT)
 INCLUDE OBJ(NCCIO)
 INCLUDE OBJ(NCCMAIN)
 INCLUDE OBJ(NCCSEC)
 INCLUDE OBJ(NCCLEV)
 INCLUDE BOOT(BCPLMEM)
 INCLUDE BOOT(BCPLBYTE)
 INCLUDE BOOT(BCPLRGS)
 INCLUDE BOOT(BCPLREG)
 ENTRY MYPROG
 NAME MYPROG(R)
/*
//SYSLMOD  DD DSN=<YOUR.LOAD>(MYPROG),DISP=SHR
//SYSUT1   DD UNIT=SYSDA,SPACE=(1024,(300,80))
//SYSPRINT DD SYSOUT=*
//GO       EXEC PGM=MYPROG,REGION=512K
//STEPLIB  DD DSN=<YOUR.LOAD>,DISP=SHR
//SYSPRINT DD SYSOUT=*
```

   The project's own jobs (generated by `tools/checks/run-bsl4-build`) are the tested form of this sketch; the sketch itself has not been run as written, and an installation must substitute its own data set names and check the record formats of each data set. The 0.2.0-rc1 tape carries the library; its installed sample is `BSL.SAMPLE(SAMPJCL)`.

## 4. Reference

Each row gives the call, what it returns, and the notes that matter. "Sets RESULT2" means it is set on every call.

### 4.1 Characters (`BSLCHR`) and strings (`BSLSTR`, G!338 to G!349)

`BSLCHR` is included source: `ISDIGIT(C)`, `ISUPPER(C)`, `ISLOWER(C)`, `ISALPHA(C)`, `ISSPACE(C)` (space, tab, newline, carriage return), `TOUPPER(C)` and `TOLOWER(C)`; they work on EBCDIC and use no global.

| Call | Returns | Notes |
| --- | --- | --- |
| `STRLEN(S)` | number of characters | |
| `STRCMP(A, B)` | -1, 0 or 1 | unsigned byte values, so EBCDIC collating order |
| `STRICMP(A, B)` | -1, 0 or 1 | as `STRCMP` after mapping lower case to upper case |
| `STRCPY(DST, CAP, SRC)` | `TRUE`, or `FALSE` unchanged | copies; overlap only when `DST = SRC` |
| `STRCAT(DST, CAP, SRC)` | `TRUE`, or `FALSE` unchanged | appends `SRC` to `DST` |
| `STRCHR(S, CH)` | index of the first `CH`, or 0 | characters are numbered from 1 |
| `STRRCHR(S, CH)` | index of the last `CH`, or 0 | |
| `STRSTR(S, PAT)` | index where `PAT` first occurs, or 0 | an empty `PAT` gives 1 |
| `STRSUB(DST, CAP, S, ST, LEN)` | `TRUE`, or `FALSE` unchanged | up to `LEN` characters from index `ST` (1 to N+1); `FALSE` for a bad `ST` or negative `LEN` |
| `STRUPR(DST, CAP, SRC)` | `TRUE`, or `FALSE` unchanged | lower case letters to upper case; `DST = SRC` allowed |
| `STRLWR(DST, CAP, SRC)` | `TRUE`, or `FALSE` unchanged | upper case letters to lower case; `DST = SRC` allowed |
| `STRTRIM(DST, CAP, SRC)` | `TRUE`, or `FALSE` unchanged | removes leading and trailing spaces, tabs and newlines; `DST = SRC` allowed |

### 4.2 Conversion (`BSLCVT`, G!312 to G!319)

Parsers return the value and set `RESULT2` to `BSLOK`, `BSLEMPTY` (no digits), `BSLINVAL` (a bad character; takes precedence) or `BSLOVFL` (does not fit); on any error they return 0. Spaces before or after are errors; leading zeros are allowed.

| Call | Returns | Notes |
| --- | --- | --- |
| `ITOA(N, DST, CAP)` | `TRUE`, or `FALSE` unchanged | signed decimal; `-` for negative, including the most negative word |
| `UTOA(N, DST, CAP)` | `TRUE`, or `FALSE` unchanged | `N` as an unsigned word, decimal |
| `ITOH(N, DST, CAP)` | `TRUE`, or `FALSE` unchanged | unsigned hexadecimal capitals, 1 to 8 digits, no leading zeros |
| `ITOB(N, DST, CAP)` | `TRUE`, or `FALSE` unchanged | unsigned binary, 1 to 32 digits, no leading zeros |
| `ATOI(S)` | the value | signed decimal, optional `+` or `-` |
| `ATOU(S)` | the value | unsigned decimal 0 to 4294967295, no sign (the result 4294967295 is the word -1) |
| `HTOI(S)` | the value | hexadecimal digits `0-9 A-F a-f`, at most 32 bits |
| `BTOI(S)` | the value | binary digits, at most 32 bits |

### 4.3 Mathematics and bits (`BSLMATH`, G!434 to G!449)

`ABS` is a reserved word of the language and is not a routine. Nothing here allocates.

| Call | Returns | Notes |
| --- | --- | --- |
| `IMIN(A, B)`, `IMAX(A, B)` | smaller or larger, signed | |
| `ISIGN(N)` | -1, 0 or 1 | |
| `ICLAMP(N, LO, HI)` | `N` limited to `LO..HI` | `LO > HI` returns `N` and sets `BSLINVAL`; sets `RESULT2` |
| `IGCD(A, B)` | greatest common divisor, never negative | `IGCD(0, 0) = 0`; 2**31 does not fit: `BSLOVFL` and 0; sets `RESULT2` |
| `ILCM(A, B)` | least common multiple, never negative | 0 if either is 0; `BSLOVFL` and 0 when it does not fit; sets `RESULT2` |
| `IPOW(B, E)` | `B` to the power `E` | `E < 0` is `BSLINVAL` and 0; `BSLOVFL` and 0 when it does not fit; `0**0 = 1`; sets `RESULT2` |
| `ISQRT(N)` | floor of the square root | `N < 0` is `BSLINVAL` and 0; sets `RESULT2` |
| `UDIV(A, B)`, `UREM(A, B)` | unsigned quotient, remainder | `B = 0` is `BSLINVAL` and 0; sets `RESULT2` |
| `BITCOUNT(N)` | number of one bits | |
| `BITCLZ(N)` | leading zero bits | 32 for 0 |
| `BITROTL(N, C)`, `BITROTR(N, C)` | rotate left or right by `C` modulo 32 | a negative `C` rotates the other way |
| `BITSHL(N, C)`, `BITSHR(N, C)` | logical shifts | 0 when `C >= 32`; `C < 0` is `BSLINVAL` and `N` is returned; sets `RESULT2` |

### 4.4 Word vectors (`BSLARR`, G!391 to G!400)

Every routine sets `RESULT2` (`BSLOK` or `BSLINVAL`); none allocates or writes outside `V!0 .. V!(N-1)`.

| Call | Returns | Notes |
| --- | --- | --- |
| `VECFILL(V, N, X)` | `TRUE`, or `FALSE` if `N < 0` | sets every element to `X` |
| `VECCOPY(DST, SRC, N)` | `TRUE`, or `FALSE` if `N < 0` | the vectors may overlap |
| `VECCMP(A, B, N)` | -1, 0 or 1 | at the first unequal pair, signed; 0 if `N <= 0` |
| `VECFIND(V, N, X)` | index of the first `X`, or -1 | |
| `VECCOUNT(V, N, X)` | number of elements equal to `X` | |
| `VECREV(V, N)` | `TRUE`, or `FALSE` if `N < 0` | reverses in place |
| `VECSWAP(A, B, N)` | `TRUE`, or `FALSE` if `N < 0` | the vectors must not partly overlap |
| `VECSUM(V, N)` | the sum, wrapping modulo 2**32 | 0 if `N <= 0` |
| `VECMIN(V, N)`, `VECMAX(V, N)` | the **index** of the first smallest or largest element | -1 when `N <= 0` |

### 4.5 Sorting and searching (`BSLSORT`, G!362 to G!369)

Every routine sets `RESULT2` (`BSLOK` or `BSLINVAL`). The sorts are heapsorts, in place and **not stable**; a comparison with ties between different words gives an unspecified order among them.

| Call | Returns | Notes |
| --- | --- | --- |
| `VECSORT(V, N)` | `TRUE`, or `FALSE` if `N < 0` | ascending, signed |
| `VECSORTD(V, N)` | `TRUE`, or `FALSE` if `N < 0` | descending |
| `VECSORTBY(V, N, CMP)` | `TRUE` or `FALSE` | order by `CMP(A, B)`: negative when `A` sorts first, zero when equal, positive when `A` sorts after; `CMP` gets element values, never indexes; `CMP = 0` is `BSLINVAL`. `STRCMP` is a valid `CMP` for a vector of strings |
| `VECISSORT(V, N)` | `TRUE` when non-decreasing | `FALSE` otherwise or if `N < 0` |
| `VECBSRCH(V, N, X)` | index of the first element equal to `X`, or -1 | the vector must be ascending |
| `VECLOWER(V, N, X)` | the first index whose element is `>= X`, 0 to `N` | -1 if `N < 0`; ascending vector |
| `VECUPPER(V, N, X)` | the first index whose element is `> X`, 0 to `N` | -1 if `N < 0`; ascending vector |
| `VECUNIQ(V, N)` | the new element count | keeps the first of each run of equal elements; words from the new count to `N-1` are unspecified |

### 4.6 Collections (`BSLCOLL`, G!371 to G!389)

Every routine sets `RESULT2`. Pop, get and peek on an empty collection return 0 with `BSLEMPTY`; an index out of range returns 0 with `BSLINVAL`.

| Call | Returns | Notes |
| --- | --- | --- |
| `XVNEW(CAP)` | the handle, or 0 | `CAP = 0` means 8; 0 with `BSLNOMEM` or, for `CAP < 0`, `BSLINVAL` |
| `XVFREE(H)` | `TRUE` | `H = 0` does nothing |
| `XVPUSH(H, X)` | `TRUE`, or `FALSE` with `BSLNOMEM` | appends; doubles the capacity when full; the handle stays the same |
| `XVPOP(H)` | the last element | removes it; 0 with `BSLEMPTY` |
| `XVPEEK(H)` | the last element | 0 with `BSLEMPTY` |
| `XVGET(H, I)` | element `I` (0-based) | 0 with `BSLINVAL` if out of range |
| `XVSET(H, I, X)` | `TRUE`, or `FALSE` with `BSLINVAL` | replaces element `I` |
| `XVSIZE(H)` | number of elements | |
| `QNEW(CAP)` | the handle, or 0 | as `XVNEW` |
| `QFREE(H)` | `TRUE` | as `XVFREE` |
| `QPUT(H, X)` | `TRUE`, or `FALSE` with `BSLNOMEM` | appends at the tail; the ring doubles when full |
| `QGET(H)` | the head element | removes it; 0 with `BSLEMPTY` |
| `QPEEK(H)` | the head element | 0 with `BSLEMPTY` |
| `QSIZE(H)` | number of elements | |
| `LSTCONS(X, L)` | the new list | its first element is `X`, followed by `L`; 0 with `BSLNOMEM` (then `L` is untouched; test `RESULT2`, since 0 is also the empty list) |
| `LSTFREE(L)` | `TRUE` | releases every node from `L` on |
| `LSTLEN(L)` | number of elements | |
| `LSTNTH(L, I)` | element `I` (0 is the first) | 0 with `BSLINVAL` if `I < 0` or past the end; the cost grows with `I` |
| `LSTREV(L)` | the new first node | reverses by relinking, no allocation; the old `L` is no longer the head |

A stack is a dynamic vector used with `XVPUSH` and `XVPOP`; there is no separate stack family.

## 5. Examples

The four programs below are tested: the project's regression suite 025 compiles each one, links it with the sections named in its comment, runs it, and compares what it prints with the output shown. The sources are the files in `bcpl-standard-library/examples/`.

### 5.1 Strings and conversion

<!-- example: bcpl-standard-library/examples/ex1.bcpl -->
```bcpl
SECTION "BSLEX1"
GET "LIBHDR"
GET "HEADERS(BSLSTR)"
GET "HEADERS(BSLCVT)"

// Example 1: strings and conversion. Trim and upper-case a string, measure
// and search it, then convert numbers to text and back.
// Link the sections BSLSTR and BSLCVT.

LET START() BE
$( LET B = VEC 20          // room for 79 characters
   LET D = VEC 4           // room for 19 characters
   STRCPY(B, 79, "  Hello, World  ")
   STRTRIM(B, 79, B)       // the destination may be the source
   WRITES(B)
   NEWLINE()
   STRUPR(B, 79, B)
   WRITES(B)
   NEWLINE()
   WRITEN(STRLEN(B))
   NEWLINE()
   WRITEN(STRSTR(B, "WORLD"))
   NEWLINE()
   ITOA(-2024, D, 19)
   WRITES(D)
   NEWLINE()
   ITOH(255, D, 19)
   WRITES(D)
   NEWLINE()
   WRITEN(ATOI("-17") + 1)
   NEWLINE()
   WRITES("BSL4 EX1 DONE*N")
   FINISH
$)
```

Output:

<!-- output: bcpl-standard-library/examples/ex1.expected -->
```
Hello, World
HELLO, WORLD
12
8
-2024
FF
-16
BSL4 EX1 DONE
```

### 5.2 Mathematics, bits and vectors

<!-- example: bcpl-standard-library/examples/ex2.bcpl -->
```bcpl
SECTION "BSLEX2"
GET "LIBHDR"
GET "HEADERS(BSLCVT)"
GET "HEADERS(BSLMATH)"
GET "HEADERS(BSLARR)"

// Example 2: mathematics, bits and word vectors, and how an error is
// reported: IPOW returns 0 and sets RESULT2 to BSLOVFL (3) when the result
// does not fit in a word. Read RESULT2 right after the call.
// Link the sections BSLCVT, BSLMATH and BSLARR.

LET START() BE
$( LET V = VEC 3
   LET D = VEC 8
   LET X = 0
   WRITEN(IGCD(84, 36))
   NEWLINE()
   WRITEN(ILCM(21, 6))
   NEWLINE()
   WRITEN(IPOW(3, 4))
   NEWLINE()
   WRITEN(ISQRT(1000))
   NEWLINE()
   WRITEN(BITCOUNT(255))
   NEWLINE()
   ITOB(10, D, 32)
   WRITES(D)
   NEWLINE()
   V!0 := 5
   V!1 := 3
   V!2 := 8
   V!3 := 1
   WRITEN(VECSUM(V, 4))
   NEWLINE()
   WRITEN(VECMAX(V, 4))     // the INDEX of the largest element
   NEWLINE()
   WRITEN(VECMIN(V, 4))
   NEWLINE()
   X := IPOW(2, 31)
   WRITEN(X)
   NEWLINE()
   WRITEN(RESULT2)
   NEWLINE()
   WRITES("BSL4 EX2 DONE*N")
   FINISH
$)
```

Output:

<!-- output: bcpl-standard-library/examples/ex2.expected -->
```
12
42
81
31
8
1010
17
2
3
0
3
BSL4 EX2 DONE
```

### 5.3 Sorting and searching

<!-- example: bcpl-standard-library/examples/ex3.bcpl -->
```bcpl
SECTION "BSLEX3"
GET "LIBHDR"
GET "HEADERS(BSLSORT)"

// Example 3: sorting and searching. Sort ascending, remove duplicates,
// search, find an insertion point and sort descending.
// Link the section BSLSORT.

LET SHOW(V, N) BE
$( FOR I = 0 TO N-1 DO
   $( WRITEN(V!I)
      WRITES(" ")
   $)
   NEWLINE()
$)

AND START() BE
$( LET V = VEC 4
   LET N = 0
   V!0 := 9
   V!1 := 4
   V!2 := 7
   V!3 := 4
   V!4 := 1
   VECSORT(V, 5)
   SHOW(V, 5)
   N := VECUNIQ(V, 5)       // the new element count
   WRITEN(N)
   NEWLINE()
   WRITEN(VECBSRCH(V, N, 7))
   NEWLINE()
   WRITEN(VECLOWER(V, N, 5))
   NEWLINE()
   VECSORTD(V, N)
   SHOW(V, N)
   WRITES("BSL4 EX3 DONE*N")
   FINISH
$)
```

Output:

<!-- output: bcpl-standard-library/examples/ex3.expected -->
```
1 4 4 7 9
4
2
2
9 7 4 1
BSL4 EX3 DONE
```

### 5.4 Collections

<!-- example: bcpl-standard-library/examples/ex4.bcpl -->
```bcpl
SECTION "BSLEX4"
GET "LIBHDR"
GET "HEADERS(BSLCOLL)"

// Example 4: collections. A stack, a queue and a linked list of integers,
// and the empty-stack case: XVPOP returns 0 and sets RESULT2 to BSLEMPTY (1),
// because 0 is also a legal element. Every collection is freed by its owner.
// Link the section BSLCOLL.

LET START() BE
$( LET S = XVNEW(0)
   LET Q = QNEW(0)
   LET L = 0
   LET E = XVNEW(0)
   LET X = 0
   XVPUSH(S, 1)
   XVPUSH(S, 2)
   XVPUSH(S, 3)
   WRITEN(XVPOP(S))         // last in, first out
   NEWLINE()
   WRITEN(XVSIZE(S))
   NEWLINE()
   QPUT(Q, 10)
   QPUT(Q, 20)
   QPUT(Q, 30)
   WRITEN(QGET(Q))          // first in, first out
   NEWLINE()
   WRITEN(QSIZE(Q))
   NEWLINE()
   L := LSTCONS(3, L)
   L := LSTCONS(2, L)
   L := LSTCONS(1, L)       // the list is now 1 2 3
   WRITEN(LSTLEN(L))
   NEWLINE()
   WRITEN(LSTNTH(L, 1))
   NEWLINE()
   X := XVPOP(E)            // E is empty
   WRITEN(X)
   NEWLINE()
   WRITEN(RESULT2)
   NEWLINE()
   XVFREE(S)
   QFREE(Q)
   LSTFREE(L)
   XVFREE(E)
   WRITES("BSL4 EX4 DONE*N")
   FINISH
$)
```

Output:

<!-- output: bcpl-standard-library/examples/ex4.expected -->
```
3
2
10
2
3
2
0
1
BSL4 EX4 DONE
```

## 6. Limitations and qualifications

- **Evidence.** The library was built and its tests were run on the project bench (Hercules with TK5) by the owner; expected values come from the header contracts and hand arithmetic, not from an independent BCPL implementation. Nothing is installed in any production data set.
- **Both ranges are full.** Each family's global numbers are used up (two reserve ranges, G!420 to G!429 and G!492 to G!499, remain). Adding a routine needs a recorded allocation.
- **Sorting is not stable.** `VECSORTBY` with ties between different words is unspecified.
- **The list is minimal.** Removing the head or stepping on is done through the public node layout; `LSTNTH` costs time proportional to the index.
- **Handles are unchecked.** A stale, doubly freed or null `XV` or `Q` handle is not detected.
- **Storage failure** was tested by taking all storage `GETVEC` would give in one region; other region sizes, or a failure with only part of an allocation obtained, were not forced.
- **Compiler workspace.** The Cambridge compiler holds a parse tree and tables in about 13,400 words per section; a very large program must be split into several sections.
- **The section table is written by hand** on MVS alone; the host tool that prints it runs on the bench's host, not on MVS.
- **Characters** are EBCDIC (CP037). Binary data is never translated.

## 7. Troubleshooting

| Symptom | Likely cause |
| --- | --- |
| Return code 16 at start-up of the program | two linked sections export the same global number, or a section is listed twice in the table |
| A library routine "does nothing" or the program fails on its first call | the section is not linked, or not listed in the section address table |
| Compile error 145 or "Region too small" | the program is too large for the compiler's workspace; split it |
| Compile error on `GET "HEADERS(...)"` | the `HEADERS` DD is missing or the member is absent; the data set must have 80-byte blocks |
| `XVNEW` or `LSTCONS` returns 0 | storage exhausted: check `RESULT2` for `BSLNOMEM` |
| A parser returns 0 | check `RESULT2`: 1 no digits, 2 a bad character, 3 does not fit |

## 8. Provenance and rights

The BSL is new project work written for this reconstruction; it is not part of the historical Cambridge distribution. The historical sources are preserved separately as evidence. This guide makes no statement about redistribution rights beyond the repository's [LICENSE.md](../../LICENSE.md) and [THIRD-PARTY-NOTICES.md](../../THIRD-PARTY-NOTICES.md); release inclusion is a separate owner decision.

## Revision notes

- 2026-12-26 — Claude Code (Claude Sonnet 5.5): created.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): moved from `docs/Guide-to-the-BCPL-Standard-Library.md` and renamed to the Diataxis form (Cleanup K.1, owner approval 2026-12-27); relative links adjusted, text unchanged.
