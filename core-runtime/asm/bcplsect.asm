***********************************************************************
* BCPLSECT - NCC static section registration (XREF table, not BCPLREG)
* Native startup-only entry; R1=primary prefix, R8=owner ledger,
* R12=global vector. Returns R15=0 and R0=primary end, or R15=16.
* Preserves R1-R14. Private vector/ledger are discarded on rejection.
* Not reentrant, like the owning BCPLMAIN.
***********************************************************************
BCPLSECT CSECT
         EXTRN BSECBEG,BSECEND,BLIB
         USING BCPLSECT,15
         STM   1,14,SCSAVE
         LR    10,15
         DROP  15
         USING BCPLSECT,10
         ST    1,SCPRIM
*
* Reserve unconditional Core Runtime slots before any import.
* G!76 is NOT reserved: the historical BLIB export takes precedence.
* G!0 is vector metadata and cannot be exported.
         L     4,=A(SCRES)
         L     3,=A(SCREND)
SCRESLP  CLR   4,3
         BE    SCTABLE
         LH    1,0(4)
         LA    9,0(1,8)
         MVI   0(9),X'04'
         LA    4,2(4)
         B     SCRESLP
*
* Check table bounds and fullword alignment before reading entries.
SCTABLE  L     7,=A(BSECBEG)
         L     6,=A(BSECEND)
         CLR   7,6
         BH    SCBAD
         LR    0,7
         OR    0,6
         N     0,=F'3'
         BNZ   SCBAD
*
* Primary must supply G!1 before any other section is imported.
         L     5,SCPRIM
         LA    11,1
         BAL   14,SCIMPORT
         ST    2,SCPEND
         CLI   1(8),X'01'
         BNE   SCBAD
*
* Table entry must be distinct from primary, BLIB and past entries.
SCNEXT   CLR   7,6
         BE    SCLIB
         L     5,0(7)
         C     5,SCPRIM
         BE    SCBAD
         C     5,=A(BLIB)
         BE    SCBAD
         L     4,=A(BSECBEG)
SCDUP    CLR   4,7
         BE    SCADD
         C     5,0(4)
         BE    SCBAD
         LA    4,4(4)
         B     SCDUP
SCADD    BAL   14,SCIMPORT
         LA    7,4(7)
         B     SCNEXT
*
* Exactly one library, resolved as BLIB at link-edit, follows apps.
SCLIB    L     5,=A(BLIB)
         C     5,SCPRIM
         BE    SCBAD
         LA    11,2
         BAL   14,SCIMPORT
         L     0,SCPEND
         SR    15,15
         B     SCDONE
*
* A CG370 prefix is 40 bytes; L998 displacement at +10 is
* a positive multiple of eight <= 4095 words. The trailer contains
* [4*MAXGN,0] followed by zero or more [4*GN, relocated address].
* R5=section base, R11=owner (1 application, 2 Base Library).
* R2=end, R3=first permissible sentinel, R4=scan pointer.
* R6/R7/table cursor, R8/ledger, R10/base, R12/G and R14/link
* stay live. All relocated addresses must belong to this section.
SCIMPORT LTR   5,5
         BZ    SCBAD
         CL    5,=X'00FFFFFF'
         BH    SCBAD
         LR    0,5
         N     0,=F'3'
         BNZ   SCBAD
         LH    2,10(5)
         CH    2,=H'48'
         BL    SCBAD
         CH    2,=H'16380'
         BH    SCBAD
         LR    0,2
         N     0,=F'7'
         BNZ   SCBAD
         AR    2,5
         CL    2,=X'01000000'
         BH    SCBAD
         LA    3,40(5)
*
* First pass locates and validates the sentinel within the prefix
* extent. The object-deck verifier must establish the actual CSECT
* length; a link-address table itself does not carry physical bounds.
         LR    4,2
SCFIND   AH    4,=H'-8'
         CLR   4,3
         BL    SCBAD
         L     9,4(4)
         LTR   9,9
         BNZ   SCFIND
         L     1,0(4)
         CL    1,=F'2796'
         BH    SCBAD
         LR    0,1
         N     0,=F'3'
         BNZ   SCBAD
         ST    4,SCSENT
*
* Second pass rejects invalid/duplicate exports before START.
* Export addresses are absolute byte addresses to halfword-aligned
* code or word-aligned data below the trailer, never to its pairs.
         LR    4,2
SCINST   AH    4,=H'-8'
         C     4,SCSENT
         BE    SCRET
         L     1,0(4)
         LTR   1,1
         BZ    SCBAD
* MAXGN tracks references. Exports may exceed it (JOB 525).
* Check each export against the actual G!699 vector limit.
         CL    1,=F'2796'
         BH    SCBAD
         LR    0,1
         N     0,=F'3'
         BNZ   SCBAD
         L     9,4(4)
         CLR   9,3
         BL    SCBAD
         CL    9,SCSENT
         BNL   SCBAD
         LR    0,9
         N     0,=F'1'
         BNZ   SCBAD
         LR    0,1
         SRL   0,2
         AR    0,8
         LR    9,0
         CLI   0(9),X'00'
         BNE   SCBAD
         STC   11,0(9)
         L     9,4(4)
         ST    9,0(1,12)
         B     SCINST
SCRET    BR    14
SCBAD    SR    0,0
         LA    15,16
SCDONE   LM    1,14,SCSAVE
         BR    14
         LTORG
         DS    0F
SCSAVE   DS    14F
SCPRIM   DS    F
SCPEND   DS    F
SCSENT   DS    F
SCRES    DC    H'6',H'11',H'12',H'13',H'14',H'15',H'16',H'17'
         DC    H'23',H'24',H'26',H'28',H'29',H'36',H'37'
         DC    H'30',H'31',H'32',H'33',H'39',H'40',H'41',H'42'
         DC    H'45',H'46',H'47',H'52',H'53',H'54',H'55'
         DC    H'85',H'86',H'87',H'88',H'310'
SCREND   EQU   *
         END   BCPLSECT
