***********************************************************************
* ICINTV20.ASM - SYSTEM/370 INTCODE INTERPRETER
* Read the version notes below before changing interpreter behavior.
***********************************************************************
         TITLE 'ICINT20 - RICHARDS INTCODE ASSEMBLER/INTERPRETER'
         PRINT NOGEN
*
* CBR.1 PRIVATE REPRESENTATION INCREMENT - NOT READY FOR MVS RUN.
* DERIVED FROM ICINT19; FOUR ASCII BYTES PER FULLWORD, MSB FIRST.
* CBR.1 COMPLETION AND LOADER INCREMENT; TARGET PROOF PENDING.
* PRESERVE ALL HISTORICAL VERSION NOTES BELOW.
*
* STRUCTURAL SYSTEM/370 TRANSLATION OF
* RICHARDS-BCPLTAPE/MR10/BCPLKIT/ICINT.
*
* V19 CAMBRIDGE GLOBAL-VECTOR CAPACITY AND STARTUP REPORT
*
* BASE:
*   ICINT V18. INTCODE EXECUTION SEMANTICS ARE UNCHANGED.
*
* V19 SCOPE:
*   - ENLARGE GLOBAL VECTOR FROM 401 TO 700 BCPL WORDS,
*     SUPPORTING G!0 THROUGH G!699 AS REQUIRED BY THE CAMBRIDGE
*     COMPILER MASTER AND SYSTEM/370 CGHDR.
*   - ENLARGE THE MATCHING OP1 GLOBAL STORE GUARD, GUSED BITMAP,
*     GLOBAL-USE TRACKING BOUNDS, AND MAPSTORE GLOBAL SCAN.
*   - SUPPLY CAMBRIDGE STACKBASE/STACKEND GLOBALS G!54/G!55.
*   - REPORT PROGRAM, STACK/WORK, AND GLOBAL CAPACITY AFTER
*     ASSEMBLY AND BEFORE EXECUTION.
*   - EXPAND RECENT-INSTRUCTION TRACE TO 64 ENTRIES, INCLUDE THE
*     CYCLE COUNT, AND DUMP IT ON GENERIC INTERROR.
*   - PLACE THE EXECUTABLE-CODE LITERAL POOL AT THE CODE/DATA
*     BOUNDARY SO THE EXISTING THREE USING REGIONS STILL REACH IT.
*   - LOAD POST-X'2FFF' MAPSTORE MESSAGE ADDRESSES THROUGH
*     THAT REACHABLE LITERAL POOL RATHER THAN ADDING A BASE REG.
*
* V18 CAMBRIDGE BOOTSTRAP CAPACITY
*
* BASE:
*   ICINT V17. EXECUTION AND HOSTING SEMANTICS ARE UNCHANGED.
*
* V18 SCOPE:
*   - ENLARGE PROGVEC FROM 20,001 TO 40,001 BCPL WORDS.
*   - ENLARGE THE MATCHING V17 OP1 PROGVEC STORE GUARD FROM
*     20,000 TO 40,000 WORDS ABOVE PROGWORD.
*   - THESE ARE CAPACITY-ONLY CHANGES JUSTIFIED BY THE CAMBRIDGE
*     SYN BOOTSTRAP PROBES; NO INTCODE OR STREAM SEMANTICS CHANGE.
*
* V17 INVALID-ADDRESS TRACE DIAGNOSTICS
*
* BASE:
*   ICINT V15. INTCODE EXECUTION AND INTCODE OUTPUT SEMANTICS ARE
*   INTENDED TO BE UNCHANGED.
*
* V17 SCOPE:
*   - RETAIN V16 STREAM AND CHARACTER-TRANSLATION BEHAVIOR.
*   - RECORD THE EIGHT MOST RECENT DECODED INTCODE INSTRUCTIONS.
*   - GUARD OP1 STORES AGAINST ADDRESSES OUTSIDE BCPL PROGRAM/GLOBAL
*     STORAGE; DUMP THE TRACE AND RETURN CODE -2 INSTEAD OF S0C4.
*
* V16 SCOPE:
*   - RETAIN V15 ARBITRARY DDNAME DISCOVERY.
*   - REPLACE FIXED GENERIC INPUT/OUTPUT POOLS WITH GETMAIN OBJECTS.
*   - KEEP INTIN, SYSPRINT, AND INTCODE AS SPECIAL STATIC STREAMS.
*   - RETURN ZERO WHEN A REQUESTED DDNAME IS NOT ALLOCATED OR WHEN A
*     CONDITIONAL GETMAIN REQUEST CANNOT BE SATISFIED.
*   - RELEASE ORDINARY STREAM STORAGE ON ENDREAD/ENDWRITE.
*   - RETAIN V14/V15 INTCODE RECORDIZATION UNCHANGED.
*   - USE 80-BYTE TEXT RECORDS FOR DISCOVERED INPUT/OUTPUT STREAMS.
*
* CGI CONTRACT:
*   MR10 CGI WR() INSERTS '/' FOLLOWED BY NEWLINE AT LINEP=71. THAT
*   SEQUENCE IS OUTPUT FORMATTING, NOT AN INTCODE TOKEN OR COMMENT.
*   A LITERAL '/' NOT FOLLOWED BY NEWLINE IS PRESERVED.
*
* V12 REPRESENTATION:
*   BCPL MEMORY/CODE POINTER = ALIGNED HOST BYTE ADDRESS / 4.
*   ORDINARY POINTER +1 THEREFORE ADVANCES ONE BCPL WORD.
*   CONVERT BACK TO A HOST BYTE ADDRESS ONLY AT MEMORY ACCESS.
*
* OPAQUE MVS STREAM HANDLES REMAIN NATIVE HOST VALUES. THEY ARE USED
* ONLY BY THE HOST-SERVICE X-OPERATIONS AND ARE NOT GENERIC BCPL MEMORY
* POINTERS.
*
* ACCEPTANCE TARGETS:
*   - V15 FACTORIAL AND INTCODE OUTPUT MUST REMAIN UNCHANGED.
*   - FINDOUTPUT("OCODE") MUST DISCOVER //OCODE WITHOUT OCODE CODE.
*   - OCODE RECORDS MUST BE DIRECTLY REUSABLE AS CGI //SYSIN INPUT.
*   - ARBITRARY VALID DDNAME STREAMS MUST USE THE SAME DISCOVERY PATH.
*   - GENERIC STREAM COUNT MUST NOT BE LIMITED BY STATIC SLOT COUNT.
*
* OBJECTIVES:
*   - KEEP THE ICINT LOGIC CLOSE TO THE ORIGINAL BCPL.
*   - KEEP MVS RECORD I/O BELOW A BCPL STREAM INTERFACE.
*   - MAKE THE BOOTSTRAP STREAM IMPLEMENTATION USEFUL AS A MODEL FOR
*     THE LATER NATIVE BCPL/MVS RUNTIME.
*
***********************************************************************
* REGISTER CONVENTIONS
***********************************************************************
*
* MVS ENTRY:
*   R1   PARAMETER LIST
*   R13  CALLER SAVE AREA
*   R14  RETURN ADDRESS
*   R15  ENTRY ADDRESS
*
* PERMANENT BASE REGISTERS:
*   R12  ICINT20+0
*   R11  ICINT20+4096
*   R10  ICINT20+8192
*
* INTERNAL CALLS:
*   R0   FUNCTION RESULT / VOLATILE
*   R1   MVS PARAMETER / VOLATILE
*   R2   ARGUMENT 1 / VOLATILE
*   R3   ARGUMENT 2 / VOLATILE
*   R4   ARGUMENT 3 / VOLATILE
*   R5   VOLATILE WORK
*   R6-R9 PRESERVED
*   R10-R12 BASE REGISTERS
*   R13  SAVE AREA
*   R14  RETURN ADDRESS
*   R15  EXTERNAL ENTRY ADDRESS
*
***********************************************************************
* --- MAIN CONTROL SECTION ---
ICINT20  CSECT
         ENTRY ICINT20
R0       EQU   0
R1       EQU   1
R2       EQU   2
R3       EQU   3
R4       EQU   4
R5       EQU   5
R6       EQU   6
R7       EQU   7
R8       EQU   8
R9       EQU   9
R10      EQU   10
R11      EQU   11
R12      EQU   12
R13      EQU   13
R14      EQU   14
R15      EQU   15
***********************************************************************
* INTCODE MANIFEST CONSTANTS
***********************************************************************
FSHIFT   EQU   13
IBIT     EQU   X'1000'
PBIT     EQU   X'0800'
GBIT     EQU   X'0400'
DBIT     EQU   X'0200'
ABITS    EQU   X'01FF'
WORDSIZE EQU   32
BYTESIZE EQU   8
LIG1     EQU   X'1401'
K2       EQU   X'C002'
X22V     EQU   X'E016'
***********************************************************************
* DYNAMIC BCPL VECTOR SIZES
***********************************************************************
LABVCNT  EQU   501
GLOBCNT  EQU   700
PROGCNT  EQU   60000
LABVLEN  EQU   LABVCNT*4
GLOBLEN  EQU   GLOBCNT*4+104      GLOBALS PLUS COUNTED EXEC PARM
PROGLEN  EQU   PROGCNT*4
TRACECNT EQU   64
TRACESZ  EQU   28
TRACELEN EQU   TRACECNT*TRACESZ
***********************************************************************
* HOST STREAM DESCRIPTOR
***********************************************************************
SDTYPE   EQU   0
SDDCB    EQU   4
SDBUF    EQU   8
SDPOS    EQU   12
SDLEN    EQU   16
SDFLAGS  EQU   20
* Upper flag bytes hold the signed RDCH result and replay state.
SDLAST   EQU   SDFLAGS
SDREPLAY EQU   SDFLAGS+2
SDNAME   EQU   24
SDLENGTH EQU   32
* DYNAMIC STREAMS EXTEND THE V15 32-BYTE DESCRIPTOR WITH A LINK WORD.
* THE DCB STARTS AT OFFSET 40 SO IT REMAINS DOUBLEWORD ALIGNED WHEN THE
* GETMAIN OBJECT ITSELF IS DOUBLEWORD ALIGNED.
SDNEXT   EQU   32
SDMEM    EQU   36             BPAM INPUT FLAG IN DYNAMIC OBJECT
DYNSDLEN EQU   40
DYDCBOFF EQU   40
STINTIN  EQU   1
STGENIN  EQU   2
STSYSPR  EQU   3
STINTCO  EQU   4
STGENOUT EQU   5
DDNAMOFF EQU   40
***********************************************************************
* PROGRAM ENTRY
***********************************************************************
         STM   R14,R12,12(R13)
         LR    R12,R15
         USING ICINT20,R12
         LA    R11,4095(R12)
         LA    R11,1(R11)
         USING ICINT20+4096,R11
         LA    R10,4095(R11)
         LA    R10,1(R10)
         USING ICINT20+8192,R10
         ST    R1,EXPLIST
         ST    R13,MAINSAVE+4
         LA    R0,MAINSAVE
         ST    R0,8(R13)
         LR    R13,R0
***********************************************************************
* OBTAIN LARGE BCPL VECTORS
***********************************************************************
         XC    LABBASE,LABBASE
         XC    GLOBBASE,GLOBBASE
         XC    PROGBASE,PROGBASE
         XC    TRBASE,TRBASE
         XC    RESULTOK,RESULTOK
         XC    APPRES,APPRES
         MVC   EXITRC,=F'16'
         MVC   EXITPH,=A(PHINIT)
         MVC   EXITWHY,=A(RINPUT)
         XC    CLEANING,CLEANING
         BAL   R14,STRMINIT
         LA    R2,SYSPRNAM
         BAL   R14,FINDOUT
         ST    R0,SYSPRINT
         LTR   R0,R0
         BZ    MAINEND
         LR    R2,R0
         BAL   R14,SELOUT
         L     R2,EXPLIST
         LTR   R2,R2
         BZ    EXEMPTY
         L     R2,0(R2)
         N     R2,=X'00FFFFFF'
         LTR   R2,R2
         BZ    EXEMPTY
         LH    R3,0(R2)
         CH    R3,=H'100'
         BH    EXPBAD
         LTR   R3,R3
         BM    EXPBAD
         BZ    EXEMPTY
         LA    R2,2(R2)
         CLI   0(R2),C'$'
         BNE   EXSAVE
         CH    R3,=H'2'
         BL    EXPBAD
         CLI   1(R2),C'$'
         BNE   EXZERO
         LA    R2,2(R2)
         SH    R3,=H'2'
         B     EXSAVE
EXZERO   CH    R3,=H'4'
         BL    EXPBAD
         CLC   0(4,R2),=C'$0T$'
         BNE   EXPBAD
         LA    R2,4(R2)
         SH    R3,=H'4'
         B     EXSAVE
EXPBAD   MVC   EXITRC,=F'88'
         MVC   EXITWHY,=A(RPARM)
         B     MAINEND
EXEMPTY  SR    R3,R3
EXSAVE   ST    R2,EXPTEXT
         ST    R3,EXPLEN
         MVC   EXITWHY,=A(RALLOC)
         GETMAIN RC,LV=LABVLEN
         LTR   R15,R15
         BNZ   MAINEND
         ST    R1,LABBASE
         L     R3,=A(LABVLEN)
         BAL   R14,CLRALLOC
         ST    R1,LABV
         GETMAIN RC,LV=GLOBLEN
         LTR   R15,R15
         BNZ   MAINEND
         ST    R1,GLOBBASE
         L     R3,=A(GLOBLEN)
         BAL   R14,CLRALLOC
         LR    R2,R1
         SRL   R2,2
         ST    R2,G
         A     R2,=A(GLOBCNT)
         ST    R2,GLOBEND
         GETMAIN RC,LV=PROGLEN
         LTR   R15,R15
         BNZ   MAINEND
         ST    R1,PROGBASE
         L     R3,=A(PROGLEN)
         BAL   R14,CLRALLOC
         LR    R2,R1
         SRL   R2,2
         ST    R2,PROGWORD
         ST    R2,P
         A     R2,=A(PROGCNT)
         ST    R2,PROGEND
         GETMAIN RC,LV=TRACELEN
         LTR   R15,R15
         BNZ   MAINEND
         ST    R1,TRBASE
         L     R3,=A(TRACELEN)
         BAL   R14,CLRALLOC
         L     R2,=A(GUSED)
         XC    0(256,R2),0(R2)
         XC    256(256,R2),256(R2)
         XC    512(188,R2),512(R2)
         XC    A,A
         XC    B,B
         XC    C,C
         XC    D,D
         XC    W,W
         MVC   EXITWHY,=A(RINPUT)
         LA    R2,INTINNAM
         BAL   R14,FINDIN
         ST    R0,SOURCE
         LTR   R0,R0
         BZ    MAINEND
         LR    R2,R0
         BAL   R14,SELIN
         MVC   EXITPH,=A(PHLOAD)
         BAL   R14,ASSEMBLE
         L     R2,PROGEND
         S     R2,P
         C     R2,=F'4'
         BL    LDCAP
         XC    CURIN,CURIN
         LA    R2,SYSINNAM
         BAL   R14,FINDIN
         ST    R0,SOURCE
         LTR   R0,R0
         BZ    NOSYSIN
         LR    R2,R0
         BAL   R14,SELIN
NOSYSIN  L     R2,=A(ATOETAB+4)
         ST    R2,ATOE
         L     R2,=A(ETOATAB+4)
         ST    R2,ETOA
         L     R2,P
         ST    R2,STKBASE
***********************************************************************
* CAMBRIDGE HOST STACK-BOUND GLOBALS
*   G!54 = STACKBASE, FIRST FREE BCPL WORD AFTER LOADED INTCODE
*   G!55 = STACKEND, FIRST WORD BEYOND THE 40,001-WORD PROGVEC
***********************************************************************
         L     R3,G
         SLL   R3,2
         L     R2,STKBASE
         ST    R2,216(R3)
* Publish counted ASCII parameters after the loader binds globals.
         L     R4,GLOBEND
         ST    R4,180(R3)
         SLL   R4,2
         L     R5,EXPLEN
         STC   R5,0(R4)
         LTR   R5,R5
         BZ    EXARG
         L     R6,EXPTEXT
         L     R7,ETOA
EXCOPY   SR    R8,R8
         IC    R8,0(R6)
         SLL   R8,2
         L     R8,0(R8,R7)
         STC   R8,1(R4)
         LA    R4,1(R4)
         LA    R6,1(R6)
         BCT   R5,EXCOPY
* K2 enters START two words above P. Its first argument is P!4.
EXARG    L     R4,PROGEND
         S     R4,P
         C     R4,=F'4'
         BH    EXPARG
         L     R5,EXPLEN
         LTR   R5,R5
         BNZ   LDCAP
         B     EXPDONE
EXPARG   L     R4,P
         SLL   R4,2
         MVC   16(4,R4),180(R3)
EXPDONE  DS    0H
         L     R2,PROGWORD
         A     R2,=A(PROGCNT)
         ST    R2,220(R3)
***********************************************************************
* POST-ASSEMBLY CAPACITY REPORT
***********************************************************************
         SR    R6,R6
         SR    R7,R7
         L     R8,=F'-1'
RPTGLOOP C     R7,=F'700'
         BNL   RPTGDONE
         L     R9,=A(GUSED)
         AR    R9,R7
         CLI   0(R9),0
         BE    RPTGNEXT
         LA    R6,1(R6)
         LR    R8,R7
RPTGNEXT LA    R7,1(R7)
         B     RPTGLOOP
RPTGDONE L     R2,=A(ENTERMSG)
         BAL   R14,WRITES
         L     R2,=A(RPTPSIZE)
         L     R3,P
         S     R3,PROGWORD
         BAL   R14,WRITEF
         L     R2,=A(RPTPCAP)
         L     R3,=A(PROGCNT)
         BAL   R14,WRITEF
         L     R2,=A(RPTFREE)
         L     R3,PROGWORD
         A     R3,=A(PROGCNT)
         S     R3,STKBASE
         BAL   R14,WRITEF
         L     R2,=A(RPTSBAS)
         L     R3,STKBASE
         BAL   R14,WRITEF
         L     R2,=A(RPTSEND)
         L     R3,PROGWORD
         A     R3,=A(PROGCNT)
         BAL   R14,WRITEF
         L     R2,=A(RPTGCAP)
         BAL   R14,WRITES
         L     R2,=A(RPTGUSE)
         LR    R3,R6
         BAL   R14,WRITEF
         LTR   R6,R6
         BZ    RPTHNONE
         L     R2,=A(RPTHIGH)
         LR    R3,R8
         BAL   R14,WRITEF
         B     RPTDONE
RPTHNONE L     R2,=A(RPTNONE)
         BAL   R14,WRITES
RPTDONE  L     R2,=A(RPTBLNK)
         BAL   R14,WRITES
         LA    R2,INITCODE
         SRL   R2,2
         ST    R2,C
         XC    CYCCNT,CYCCNT
         XC    TRIDX,TRIDX
         XC    TRCOUNT,TRCOUNT
         MVC   EXITPH,=A(PHEXEC)
         BAL   R14,INTERPRT
         L     R2,SYSPRINT
         BAL   R14,SELOUT
         CLI   RESULTOK,1
         BNE   MAINEND
         L     R2,=A(EXECMSG)
         L     R3,CYCCNT
         L     R4,APPRES
         BAL   R14,WRITEF
MAINEND  MVI   CLEANING,1
         BAL   R14,CLOSEALL
         L     R1,TRBASE
         LTR   R1,R1
         BZ    MFREEP
         FREEMAIN R,LV=TRACELEN,A=(R1)
         XC    TRBASE,TRBASE
MFREEP   DS    0H
         L     R1,PROGBASE
         LTR   R1,R1
         BZ    MFREEG
         FREEMAIN R,LV=PROGLEN,A=(R1)
         XC    PROGBASE,PROGBASE
MFREEG   DS    0H
         L     R1,GLOBBASE
         LTR   R1,R1
         BZ    MFREEL
         FREEMAIN R,LV=GLOBLEN,A=(R1)
         XC    GLOBBASE,GLOBBASE
MFREEL   DS    0H
         L     R1,LABBASE
         LTR   R1,R1
         BZ    MREPORT
         FREEMAIN R,LV=LABVLEN,A=(R1)
         XC    LABBASE,LABBASE
MREPORT  DS    0H
         L     R2,SYSPRINT
         LTR   R2,R2
         BZ    MRETURN
         TM    SDFLAGS+3(R2),X'01'
         BZ    MRETURN
         BAL   R14,SELOUT
         L     R2,SYSPRINT
         L     R3,SDPOS(R2)
         LTR   R3,R3
         BZ    MCMSUM
         BAL   R14,PUTREC
MCMSUM   BAL   R14,COMPREP
         LA    R2,SYSPRSD
         BAL   R14,CLOSESTR
MRETURN  L     R15,EXITRC
         L     R13,4(R13)
         XC    8(4,R13),8(R13)
         LM    R0,R12,20(R13)
         L     R14,12(R13)
         BR    R14
* R1 IS ACQUIRED ADDRESS; R3 IS BYTE LENGTH. ZERO VIA MVCL.
CLRALLOC LTR   R1,R1
         BNP   MAINEND
         LR    R2,R1
         N     R2,=F'3'
         BNZ   MAINEND
         LR    R2,R1
         AR    R2,R3
         BO    MAINEND
         C     R2,=X'01000000'
         BH    MAINEND
         LR    R2,R1
         SR    R4,R4
         SR    R5,R5
         MVCL  R2,R4
         BR    R14
COMPREP  ST    R14,COMPRET
         L     R2,=A(CMHEAD)
         BAL   R14,WRITES
         L     R3,EXITRC
         L     R2,=A(CMTABLE)
         C     R3,=F'88'
         BNE   CMNORMAL
         LA    R3,16
CMNORMAL L     R2,0(R3,R2)
         BAL   R14,WRITES
         L     R2,=A(CMPHASE)
         BAL   R14,WRITES
         L     R2,EXITPH
         BAL   R14,WRITES
         L     R2,=A(CMRC)
         L     R3,EXITRC
         BAL   R14,WRITEF
         CLI   RESULTOK,1
         BNE   CMNORES
         L     R2,=A(CMRESULT)
         L     R3,APPRES
         BAL   R14,WRITEF
         B     CMWHY
CMNORES  L     R2,=A(CMNONE)
         BAL   R14,WRITES
CMWHY    L     R2,=A(CMREASON)
         BAL   R14,WRITES
         L     R2,EXITWHY
         BAL   R14,WRITES
         LA    R2,21
         BAL   R14,HOSTWR
         L     R14,COMPRET
         BR    R14
         DS    0F
COMPRET  DS    F
EXITRC   DS    F
EXITPH   DS    F
EXITWHY  DS    F
APPRES   DS    F
RESULTOK DS    F
CLEANING DS    F
PROGEND  DS    F
GLOBEND  DS    F
MAINSAVE DS    18F
***********************************************************************
* ASSEMBLE
***********************************************************************
ASSEMBLE DS    0H
         ST    R14,ASMRET
         STM   R6,R9,ASMSAVE
         XC    FVAR,FVAR
ACLEAR   SR    R4,R4
ACLRTST  C     R4,=F'500'
         BH    ACLRDONE
         L     R2,LABV
         LR    R3,R4
         SLL   R3,2
         SR    R5,R5
         ST    R5,0(R3,R2)
         LA    R4,1(R4)
         B     ACLRTST
ACLRDONE XC    CP,CP
ANEXT    BAL   R14,RCH
ASW      CLI   CHEOF,1
         BE    CASEZ
         CLI   CH,C'0'
         BL    ASW1
         CLI   CH,C'9'
         BNH   ADIGIT
ASW1     CLI   CH,C'$'
         BE    ANEXT
         CLI   CH,C' '
         BE    ANEXT
         CLI   CH,X'15'
         BE    ANEXT
         CLI   CH,C'L'
         BE    CASEL
         CLI   CH,C'S'
         BE    CASES
         CLI   CH,C'A'
         BE    CASEA
         CLI   CH,C'J'
         BE    CASEJ
         CLI   CH,C'T'
         BE    CASET
         CLI   CH,C'F'
         BE    CASEF
         CLI   CH,C'K'
         BE    CASEK
         CLI   CH,C'X'
         BE    CASEX
         CLI   CH,C'C'
         BE    CASEC
         CLI   CH,C'D'
         BE    CASED
         CLI   CH,C'G'
         BE    CASEG
         CLI   CH,C'Z'
         BE    CASEZ
         B     ADEFAULT
ADEFAULT L     R2,=A(RTOKEN)
         B     LDFAIL
ADIGIT   BAL   R14,RDN
         LR    R2,R0
         BAL   R14,SETLAB
         XC    CP,CP
         B     ASW
CASEL    XC    FVAR,FVAR
         B     AINST
CASES    MVC   FVAR,=F'1'
         B     AINST
CASEA    MVC   FVAR,=F'2'
         B     AINST
CASEJ    MVC   FVAR,=F'3'
         B     AINST
CASET    MVC   FVAR,=F'4'
         B     AINST
CASEF    MVC   FVAR,=F'5'
         B     AINST
CASEK    MVC   FVAR,=F'6'
         B     AINST
CASEX    MVC   FVAR,=F'7'
         B     AINST
CASEC    BAL   R14,RCH
         BAL   R14,RDN
         LR    R2,R0
         LTR   R2,R2
         BM    LDBYTE
         C     R2,=F'255'
         BH    LDBYTE
         BAL   R14,STC
         B     ASW
CASED    BAL   R14,RCH
         CLI   CH,C'L'
         BE    CADLAB
         BAL   R14,RDN
         LR    R2,R0
         BAL   R14,STW
         B     ASW
CADLAB   BAL   R14,RCH
         SR    R2,R2
         BAL   R14,STW
         BAL   R14,RDN
         LR    R2,R0
         L     R3,P
         BCTR  R3,0
         SLL   R3,2
         BAL   R14,LABREF
         B     ASW
CASEG    BAL   R14,RCH
         BAL   R14,RDN
         LR    R3,R0
         LTR   R3,R3
         BM    LDGLOB
         C     R3,=A(GLOBCNT)
         BNL   LDGLOB
         L     R5,=A(GUSED)
         AR    R5,R3
         MVI   0(R5),1
         L     R2,G
         AR    R2,R3
         SLL   R2,2
         ST    R2,A
         CLI   CH,C'L'
         BE    CAGLAB
         L     R2,=A(RGSYN)
         B     LDFAIL
CAGLAB   BAL   R14,RCH
CAGCONT  L     R2,A
         BAL   R14,CHKGPEND
         L     R2,A
         SR    R3,R3
         ST    R3,0(R2)
         BAL   R14,RDN
         LR    R2,R0
         L     R3,A
         BAL   R14,LABREF
         B     ASW
CASEZ    SR    R8,R8
AZTEST   C     R8,=F'500'
         BH    AZDONE
         L     R2,LABV
         LR    R3,R8
         SLL   R3,2
         L     R5,0(R3,R2)
         LTR   R5,R5
         BNP   AZNEXT
         L     R2,=A(RUNSET)
         B     LDFAIL
AZNEXT   LA    R8,1(R8)
         B     AZTEST
AZDONE   CLI   CHEOF,1
         BE    ASMRTN
         B     ACLEAR
AINST    L     R2,FVAR
         SLL   R2,FSHIFT
         ST    R2,W
         BAL   R14,RCH
         CLI   CH,C'I'
         BNE   ACHKP
         L     R2,W
         A     R2,=F'4096'
         ST    R2,W
         BAL   R14,RCH
ACHKP    CLI   CH,C'P'
         BNE   ACHKG
         L     R2,W
         A     R2,=F'2048'
         ST    R2,W
         BAL   R14,RCH
ACHKG    CLI   CH,C'G'
         BNE   ACHKL
         L     R2,W
         A     R2,=F'1024'
         ST    R2,W
         BAL   R14,RCH
ACHKL    CLI   CH,C'L'
         BE    AOPLAB
         BAL   R14,RDN
         ST    R0,A
         L     R3,W
         N     R3,=F'1024'
         LTR   R3,R3
         BZ    AUSEDOK
         L     R3,A
         C     R3,=F'0'
         BL    LDGLOB
         C     R3,=A(GLOBCNT)
         BNL   LDGLOB
         L     R5,=A(GUSED)
         AR    R5,R3
         MVI   0(R5),1
AUSEDOK  LR    R3,R0
         N     R3,=F'511'
         CR    R3,R0
         BE    AOPSHORT
         BAL   R14,ROOMTWO
         L     R2,W
         A     R2,=F'512'
         BAL   R14,STW
         L     R2,A
         BAL   R14,STW
         B     ASW
AOPSHORT L     R2,W
         A     R2,A
         BAL   R14,STW
         B     ASW
AOPLAB   BAL   R14,RCH
         BAL   R14,ROOMTWO
         L     R2,W
         A     R2,=F'512'
         BAL   R14,STW
         SR    R2,R2
         BAL   R14,STW
         BAL   R14,RDN
         LR    R2,R0
         L     R3,P
         BCTR  R3,0
         SLL   R3,2
         BAL   R14,LABREF
         B     ASW
ASMRTN   LM    R6,R9,ASMSAVE
         L     R14,ASMRET
         BR    R14
ASMRET   DS    F
ASMSAVE  DS    4F
***********************************************************************
* STW / STC / INPUT HELPERS
***********************************************************************
STW      DS    0H
         L     R3,P
         C     R3,PROGEND
         BNL   LDCAP
         LR    R4,R3
         SLL   R4,2
         ST    R2,0(R4)
         LA    R3,1(R3)
         ST    R3,P
         XC    CP,CP
         BR    R14
STC      DS    0H
         ST    R14,STCRET
         ST    R7,STCSV7
         LR    R7,R2
         L     R3,CP
         LTR   R3,R3
         BNZ   STCHAVE
         SR    R2,R2
         BAL   R14,STW
         MVC   CP,=A(WORDSIZE)
STCHAVE  L     R3,CP
         S     R3,=A(BYTESIZE)
         ST    R3,CP
         LA    R4,24
         SR    R4,R3
         SRL   R4,3
         L     R2,P
         BCTR  R2,0
         SLL   R2,2
         STC   R7,0(R4,R2)
         L     R7,STCSV7
         L     R14,STCRET
         BR    R14
STCRET   DS    F
STCSV7   DS    F
RCH      DS    0H
         ST    R14,RCHRET
RCHREP   BAL   R14,HOSTRD
         LTR   R0,R0
         BM    RCHEOF
         MVI   CHEOF,0
         STC   R0,CH
         CLI   CH,C'/'
         BNE   RCHRTN
RCHCOMM  CLI   CH,X'15'
         BE    RCHREP
         BAL   R14,HOSTRD
         LTR   R0,R0
         BM    RCHEOF
         STC   R0,CH
         B     RCHCOMM
RCHEOF   MVI   CHEOF,1
         MVI   CH,X'00'
RCHRTN   L     R14,RCHRET
         BR    R14
RCHRET   DS    F
RDN      DS    0H
         ST    R14,RDNRET
         STM   R7,R9,RDNSAVE
         SR    R7,R7
         SR    R8,R8
         CLI   CH,C'-'
         BNE   RDNFIRST
         LA    R8,1
         BAL   R14,RCH
RDNFIRST CLI   CH,C'0'
         BL    LDDIG
         CLI   CH,C'9'
         BH    LDDIG
RDNTST   CLI   CH,C'0'
         BL    RDNDONE
         CLI   CH,C'9'
         BH    RDNDONE
         C     R7,=F'-214748364'
         BL    LDNUM
         SR    R2,R2
         IC    R2,CH
         S     R2,=F'240'
         C     R7,=F'-214748364'
         BNE   RDNMUL
         C     R2,=F'8'
         BH    LDNUM
RDNMUL   LR    R3,R7
         SLL   R7,3
         SLL   R3,1
         AR    R7,R3
         SR    R7,R2
         BO    LDNUM
         BAL   R14,RCH
         B     RDNTST
RDNDONE  LTR   R8,R8
         BNZ   RDNPOS
         C     R7,=X'80000000'
         BE    LDNUM
         LCR   R7,R7
RDNPOS   LR    R0,R7
         LM    R7,R9,RDNSAVE
         L     R14,RDNRET
         BR    R14
RDNRET   DS    F
RDNSAVE  DS    3F
SETLAB   DS    0H
         ST    R14,SETRET
         STM   R6,R9,SETSAVE
         BAL   R14,CHKLAB
         LR    R8,R2
         L     R3,LABV
         LR    R4,R8
         SLL   R4,2
         L     R5,0(R4,R3)
         LTR   R5,R5
         BM    LDDUP
         SR    R9,R9
SETWHIL  LTR   R5,R5
         BZ    SETDONE
         BAL   R14,CHKFIX
         LA    R9,1(R9)
         C     R9,=A(PROGCNT+GLOBCNT)
         BH    LDFIX
         L     R6,0(R5)
         L     R7,P
         ST    R7,0(R5)
         LR    R5,R6
         B     SETWHIL
SETDONE  L     R3,LABV
         LR    R4,R8
         SLL   R4,2
         L     R5,P
         LCR   R5,R5
         ST    R5,0(R4,R3)
         LM    R6,R9,SETSAVE
         L     R14,SETRET
         BR    R14
SETRET   DS    F
SETSAVE  DS    4F
LABREF   DS    0H
         ST    R14,LABRRET
         STM   R6,R9,LABSAVE
         BAL   R14,CHKLAB
         LR    R8,R3
         L     R4,LABV
         LR    R5,R2
         SLL   R5,2
         L     R6,0(R5,R4)
         LTR   R6,R6
         BM    LRKNOWN
         ST    R8,0(R5,R4)
         B     LRADD
LRKNOWN  LCR   R6,R6
LRADD    L     R7,0(R8)
         AR    R7,R6
         ST    R7,0(R8)
         LM    R6,R9,LABSAVE
         L     R14,LABRRET
         BR    R14
LABRRET  DS    F
LABSAVE  DS    4F
ROOMTWO  L     R3,PROGEND
         S     R3,P
         C     R3,=F'2'
         BL    LDCAP
         BR    R14
CHKLAB   LTR   R2,R2
         BM    LDLABEL
         C     R2,=A(LABVCNT)
         BNL   LDLABEL
         BR    R14
* R5 IS HOST FIXUP ADDRESS; R3/R4 VOLATILE.
CHKFIX   LTR   R5,R5
         BNP   LDFIX
         LR    R3,R5
         N     R3,=F'3'
         BNZ   LDFIX
         LR    R3,R5
         SRL   R3,2
         C     R3,PROGWORD
         BL    FIXGLOB
         C     R3,P
         BL    FIXOK
FIXGLOB  C     R3,G
         BL    LDFIX
         C     R3,GLOBEND
         BNL   LDFIX
FIXOK    BR    R14
* CHECK ALL PENDING CHAINS BEFORE REASSIGNING A GLOBAL.
CHKGPEND ST    R14,CGPRET
         STM   R6,R9,CGPSAVE
         LR    R6,R2
         SR    R7,R7
CGPLOOP  C     R7,=A(LABVCNT)
         BNL   CGPDONE
         L     R8,LABV
         LR    R3,R7
         SLL   R3,2
         L     R5,0(R3,R8)
         LTR   R5,R5
         BNP   CGPNEXT
         SR    R9,R9
CGPCHAIN CR    R5,R6
         BE    LDFIX
         BAL   R14,CHKFIX
         LA    R9,1(R9)
         C     R9,=A(PROGCNT+GLOBCNT)
         BH    LDFIX
         L     R5,0(R5)
         LTR   R5,R5
         BNZ   CGPCHAIN
CGPNEXT  LA    R7,1(R7)
         B     CGPLOOP
CGPDONE  LM    R6,R9,CGPSAVE
         L     R14,CGPRET
         BR    R14
CGPRET   DS    F
CGPSAVE  DS    4F
LDCAP    L     R2,=A(RCAP)
         B     LDFAIL
LDNUM    L     R2,=A(RNUM)
         B     LDFAIL
LDDIG    L     R2,=A(RDIG)
         B     LDFAIL
LDBYTE   L     R2,=A(RBYTE)
         B     LDFAIL
LDGLOB   L     R2,=A(RGLOB)
         B     LDFAIL
LDLABEL  L     R2,=A(RLABEL)
         B     LDFAIL
LDDUP    L     R2,=A(RDUP)
         B     LDFAIL
LDFIX    L     R2,=A(RFIX)
         B     LDFAIL
LDFAIL   ST    R2,EXITWHY
         MVC   EXITRC,=F'12'
         MVC   EXITPH,=A(PHLOAD)
         B     MAINEND
***********************************************************************
* V12 INTCODE REPRESENTATION CONTRACT
***********************************************************************
*
* RICHARDS ICINT IS DEFINED IN BCPL WORD ADDRESSES. V11 STORED P, G,
* C, LABELS, AND OTHER BCPL POINTER VALUES AS NATIVE S/370 BYTE
* ADDRESSES. THAT BREAKS ORDINARY BCPL POINTER ARITHMETIC AFTER A
* POINTER ESCAPES INTO AN UNTYPED VALUE (FOR EXAMPLE WRITEF T:=T+1).
*
* V12 STORES EVERY BCPL MEMORY/CODE POINTER AS:
*
*       BCPL POINTER VALUE = ALIGNED HOST BYTE ADDRESS / 4
*
* THEREFORE:
*       POINTER + 1        -> NEXT BCPL WORD
*       POINTER + N        -> N BCPL WORDS
*       POINTER DIFFERENCE -> WORD DISTANCE
*
* ONLY A HOST MEMORY ACCESS CONVERTS BACK:
*
*       HOST BYTE ADDRESS = BCPL POINTER VALUE << 2
*
* P, G, C AND RESOLVED LABELS ALL USE THIS WORD-ADDRESS FORM.
* A AND B REMAIN UNTYPED BCPL VALUES AND MAY CARRY SUCH POINTERS.
* D IS AN ORDINARY BCPL VALUE; PBIT/GBIT ADD WORD ADDRESSES DIRECTLY.
* IBIT TRANSLATES D TO A HOST BYTE ADDRESS ONLY FOR THE DEREFERENCE.
*
***********************************************************************
***********************************************************************
* INTERPRET
***********************************************************************
INTERPRT DS    0H
         ST    R14,INTRETAD
         STM   R6,R9,INTSAVE
FETCH    L     R2,CYCCNT
         LA    R2,1(R2)
         ST    R2,CYCCNT
         L     R3,C
         LR    R1,R3
         SLL   R1,2
         L     R4,0(R1)
         ST    R4,W
         LA    R3,1(R3)
         ST    R3,C
         LR    R5,R4
         N     R5,=F'512'
         LTR   R5,R5
         BNZ   FLONG
         LR    R5,R4
         N     R5,=F'511'
         ST    R5,D
         B     FDREADY
FLONG    L     R3,C
         LR    R1,R3
         SLL   R1,2
         L     R5,0(R1)
         ST    R5,D
         LA    R3,1(R3)
         ST    R3,C
FDREADY  LR    R5,R4
         N     R5,=F'2048'
         LTR   R5,R5
         BZ    FNOP
         L     R5,D
         A     R5,P
         BO    EXFRAME
         ST    R5,D
FNOP     LR    R5,R4
         N     R5,=F'1024'
         LTR   R5,R5
         BZ    FNOG
         L     R5,D
         LTR   R5,R5
         BM    EXGLOBAL
         C     R5,=A(GLOBCNT)
         BNL   EXGLOBAL
         A     R5,G
         ST    R5,D
FNOG     LR    R5,R4
         N     R5,=F'4096'
         LTR   R5,R5
         BZ    FNOI
         L     R5,D
         SLL   R5,2
         L     R5,0(R5)
         ST    R5,D
FNOI     BAL   R14,TRRECORD
         L     R2,W
         SRL   R2,FSHIFT
         C     R2,=F'0'
         BE    OP0
         C     R2,=F'1'
         BE    OP1
         C     R2,=F'2'
         BE    OP2
         C     R2,=F'3'
         BE    OP3
         C     R2,=F'4'
         BE    OP4
         C     R2,=F'5'
         BE    OP5
         C     R2,=F'6'
         BE    OP6
         C     R2,=F'7'
         BE    OP7
         B     INTERROR
INTERROR L     R2,=A(RINST)
INTFAULT ST    R2,EXITWHY
         MVC   EXITRC,=F'12'
         L     R2,A
         ST    R2,MSA
         L     R2,B
         ST    R2,MSB
         L     R2,C
         ST    R2,MSC
         L     R2,D
         ST    R2,MSD
         L     R2,P
         ST    R2,MSP
         L     R2,W
         ST    R2,MSW
         L     R2,CYCCNT
         ST    R2,MSCYC
         L     R2,SYSPRINT
         BAL   R14,SELOUT
         L     R2,=A(INTEMSG)
         L     R3,C
         S     R3,PROGWORD
         BAL   R14,WRITEF
         BAL   R14,TRDUMP
         BAL   R14,MAPSTORE
         B     INTRTN
OP0      L     R2,A
         ST    R2,B
         L     R2,D
         ST    R2,A
         B     FETCH
OP1      L     R2,D
* V17: OP1 STORES THROUGH A BCPL WORD POINTER. ACCEPT ADDRESSES ONLY
* WITHIN THE TWO BCPL MEMORY AREAS THAT INTCODE MAY ADDRESS DIRECTLY.
         L     R3,PROGWORD
         CR    R2,R3
         BL    OP1CHKG
         A     R3,=A(PROGCNT-1)
         CR    R2,R3
         BNH   OP1STORE
OP1CHKG  L     R3,G
         CR    R2,R3
         BL    OP1BAD
         A     R3,=F'699'
         CR    R2,R3
         BH    OP1BAD
OP1STORE SLL   R2,2
         L     R3,A
         ST    R3,0(R2)
         B     FETCH
OP1BAD   L     R2,=A(RSTORE)
         B     INTFAULT
OP2      L     R2,A
         A     R2,D
         ST    R2,A
         B     FETCH
OP3      L     R2,D
         ST    R2,C
         B     FETCH
OP4      L     R2,A
         X     R2,=F'-1'
         ST    R2,A
OP5      L     R2,A
         LTR   R2,R2
         BNZ   OP5DONE
         L     R2,D
         ST    R2,C
OP5DONE  B     FETCH
OP6      L     R2,D
         LTR   R2,R2
         BM    EXFRAME
         L     R3,P
         C     R3,STKBASE
         BL    EXFRAME
         C     R3,PROGEND
         BNL   EXFRAME
         AR    R2,R3
         BO    EXFRAME
         L     R4,PROGEND
         BCTR  R4,0
         CR    R2,R4
         BNL   EXFRAME
         ST    R2,D
         LR    R4,R2
         SLL   R4,2
         L     R3,P
         ST    R3,0(R4)
         L     R3,C
         ST    R3,4(R4)
         ST    R2,P
         L     R3,A
         ST    R3,C
         B     FETCH
OP7      L     R2,D
         C     R2,=F'1'
         BE    X1
         C     R2,=F'2'
         BE    X2
         C     R2,=F'3'
         BE    X3
         C     R2,=F'4'
         BE    X4
         C     R2,=F'5'
         BE    X5
         C     R2,=F'6'
         BE    X6
         C     R2,=F'7'
         BE    X7
         C     R2,=F'8'
         BE    X8
         C     R2,=F'9'
         BE    X9
         C     R2,=F'10'
         BE    X10
         C     R2,=F'11'
         BE    X11
         C     R2,=F'12'
         BE    X12
         C     R2,=F'13'
         BE    X13
         C     R2,=F'14'
         BE    X14
         C     R2,=F'15'
         BE    X15
         C     R2,=F'16'
         BE    X16
         C     R2,=F'17'
         BE    X17
         C     R2,=F'18'
         BE    X18
         C     R2,=F'19'
         BE    X19
         C     R2,=F'20'
         BE    X20
         C     R2,=F'21'
         BE    X21
         C     R2,=F'22'
         BE    X22
         C     R2,=F'23'
         BE    X23
         C     R2,=F'24'
         BE    X24
         C     R2,=F'25'
         BE    X25
         C     R2,=F'26'
         BE    X26
         C     R2,=F'27'
         BE    X27
         C     R2,=F'28'
         BE    X28
         C     R2,=F'29'
         BE    X29
         C     R2,=F'30'
         BE    X30
         C     R2,=F'31'
         BE    X31
         C     R2,=F'32'
         BE    X32
         C     R2,=F'33'
         BE    X33
         C     R2,=F'34'
         BE    X34
         C     R2,=F'35'
         BE    X35
         C     R2,=F'36'
         BE    X36
         C     R2,=F'37'
         BE    X37
         C     R2,=F'46'
         BE    FLTGO
         C     R2,=F'40'
         BE    X40
         C     R2,=F'41'
         BE    X41
         C     R2,=F'42'
         BE    X42
         C     R2,=F'43'
         BE    X43
         B     INTERROR
FLTGO    L     R8,=A(FLTREC)
         BR    R8
X1       L     R2,A
         SLL   R2,2
         L     R2,0(R2)
         ST    R2,A
         B     FETCH
X2       L     R2,A
         LCR   R2,R2
         ST    R2,A
         B     FETCH
X3       L     R2,A
         X     R2,=F'-1'
         ST    R2,A
         B     FETCH
X4       L     R2,P
         SLL   R2,2
         L     R3,4(R2)
         ST    R3,C
         L     R3,0(R2)
         ST    R3,P
         B     FETCH
***********************************************************************
* X5 - MULTIPLY - V11 CORRECTION
***********************************************************************
X5       L     R3,B
         M     R2,A
         ST    R3,A
         B     FETCH
X6       BAL   R14,DIVINT
         ST    R0,A
         B     FETCH
X7       BAL   R14,REMINT
         ST    R0,A
         B     FETCH
X8       L     R2,B
         A     R2,A
         ST    R2,A
         B     FETCH
X9       L     R2,B
         S     R2,A
         ST    R2,A
         B     FETCH
X10      L     R2,B
         C     R2,A
         BE    X10T
         SR    R2,R2
         ST    R2,A
         B     FETCH
X10T     L     R2,=F'-1'
         ST    R2,A
         B     FETCH
X11      L     R2,B
         C     R2,A
         BNE   X11T
         SR    R2,R2
         ST    R2,A
         B     FETCH
X11T     L     R2,=F'-1'
         ST    R2,A
         B     FETCH
X12      L     R2,B
         C     R2,A
         BL    X12T
         SR    R2,R2
         ST    R2,A
         B     FETCH
X12T     L     R2,=F'-1'
         ST    R2,A
         B     FETCH
X13      L     R2,B
         C     R2,A
         BNL   X13T
         SR    R2,R2
         ST    R2,A
         B     FETCH
X13T     L     R2,=F'-1'
         ST    R2,A
         B     FETCH
X14      L     R2,B
         C     R2,A
         BH    X14T
         SR    R2,R2
         ST    R2,A
         B     FETCH
X14T     L     R2,=F'-1'
         ST    R2,A
         B     FETCH
X15      L     R2,B
         C     R2,A
         BNH   X15T
         SR    R2,R2
         ST    R2,A
         B     FETCH
X15T     L     R2,=F'-1'
         ST    R2,A
         B     FETCH
X16      BAL   R14,SHLINT
         ST    R0,A
         B     FETCH
X17      BAL   R14,SHRINT
         ST    R0,A
         B     FETCH
X18      L     R2,B
         N     R2,A
         ST    R2,A
         B     FETCH
X19      L     R2,B
         O     R2,A
         ST    R2,A
         B     FETCH
X20      L     R2,B
         X     R2,A
         ST    R2,A
         B     FETCH
X21      L     R2,B
         X     R2,A
         X     R2,=F'-1'
         ST    R2,A
         B     FETCH
X22      SR    R0,R0
         B     NORMALRT
X23      L     R2,C
         LR    R1,R2
         SLL   R1,2
         L     R3,0(R1)
         ST    R3,B
         L     R4,4(R1)
         ST    R4,D
X23LOOP  L     R3,B
         LTR   R3,R3
         BZ    X23DONE
         BCTR  R3,0
         ST    R3,B
         L     R2,C
         LA    R2,2(R2)
         ST    R2,C
         LR    R1,R2
         SLL   R1,2
         L     R3,A
         C     R3,0(R1)
         BNE   X23LOOP
         L     R4,4(R1)
         ST    R4,D
X23DONE  L     R2,D
         ST    R2,C
         B     FETCH
X24      L     R2,A
         BAL   R14,SELIN
         B     FETCH
X25      L     R2,A
         BAL   R14,SELOUT
         B     FETCH
X40      L     R2,CURIN
         LTR   R2,R2
         BZ    FETCH
         CLI   SDREPLAY(R2),1
         BNE   FETCH
         MVI   SDREPLAY(R2),2
         B     FETCH
* Skip the selected physical record, including its synthetic newline.
X41      L     R2,CURIN
         LTR   R2,R2
         BZ    FETCH
         SR    R4,R4
         IC    R4,SDREPLAY(R2)
         MVI   SDREPLAY(R2),0
         TM    SDFLAGS+3(R2),X'02'
         BO    FETCH
         L     R3,SDPOS(R2)
         C     R3,SDLEN(R2)
         BNH   X41END
* Position past SDLEN means next GET, or a queued synthetic newline.
         CH    R4,=H'2'
         BE    FETCH
         BAL   R14,GETREC
         LTR   R0,R0
         BNZ   FETCH
         L     R2,CURIN
X41END   L     R3,SDLEN(R2)
         LA    R3,1(R3)
         ST    R3,SDPOS(R2)
         B     FETCH
X26      L     R2,CURIN
         LTR   R2,R2
         BZ    X26READ
         CLI   SDREPLAY(R2),2
         BNE   X26READ
         LH    R0,SDLAST(R2)
         B     X26SAVE
X26READ  BAL   R14,HOSTRD
         LTR   R0,R0
         BM    X26DONE
         LR    R2,R0
         SLL   R2,2
         L     R3,ETOA
         L     R0,0(R2,R3)
X26DONE  L     R2,CURIN
         LTR   R2,R2
         BZ    X26RET
X26SAVE  STH   R0,SDLAST(R2)
         MVI   SDREPLAY(R2),1
X26RET   ST    R0,A
         B     FETCH
X27      L     R2,A
         SLL   R2,2
         L     R3,ATOE
         L     R2,0(R2,R3)
         BAL   R14,HOSTWR
         B     FETCH
X28      L     R2,A
         BAL   R14,STRING37
         LTR   R0,R0
         BZ    X28RET
         LR    R2,R0
         BAL   R14,FINDIN
X28RET   ST    R0,A
         B     FETCH
X29      L     R2,A
         BAL   R14,STRING37
         LTR   R0,R0
         BZ    X29RET
         LR    R2,R0
         BAL   R14,FINDOUT
X29RET   ST    R0,A
         B     FETCH
X30      L     R0,A
NORMALRT ST    R0,APPRES
         MVI   RESULTOK,1
         CLC   EXITPH,=A(PHCLEAN)
         BE    INTRTN
         MVC   EXITWHY,=A(RNONE)
         XC    EXITRC,EXITRC
         LTR   R0,R0
         BZ    INTRTN
         MVC   EXITRC,=F'8'
         B     INTRTN
X31      L     R2,P
         SLL   R2,2
         L     R3,0(R2)
         ST    R3,A
         B     FETCH
X32      L     R2,A
         ST    R2,P
         L     R2,B
         ST    R2,C
         B     FETCH
X33      BAL   R14,ENDREAD
         B     FETCH
X34      BAL   R14,ENDWRITE
         B     FETCH
X35      L     R2,B
         LTR   R2,R2
         BM    EXAPT
         L     R3,P
         C     R3,STKBASE
         BL    EXAPT
         L     R4,PROGEND
         BCTR  R4,0
         CR    R3,R4
         BNL   EXAPT
         A     R2,=F'1'
         BO    EXAPT
         AR    R2,R3
         BO    EXAPT
         L     R4,PROGEND
         S     R4,=F'3'
         CR    R2,R4
         BNL   EXAPT
         ST    R2,D
         L     R3,P
         LR    R5,R3
         SLL   R5,2
         LR    R1,R2
         SLL   R1,2
         L     R4,0(R5)
         L     R0,4(R5)
         ST    R4,0(R1)
         ST    R0,4(R1)
         ST    R3,8(R1)
         L     R4,B
         ST    R4,12(R1)
         ST    R2,P
         L     R4,A
         ST    R4,C
         B     FETCH
* Validate the three-word destination before entering the formatter.
X42      L     R2,A
         C     R2,PROGWORD
         BL    EXBYTE
         L     R3,PROGEND
         SH    R3,=H'3'
         CR    R2,R3
         BH    EXBYTE
         SLL   R2,2
         L     R8,=A(DATEFMT)
         BALR  R14,R8
         LTR   R0,R0
         BZ    FETCH
         XC    A,A
         B     FETCH
* Set job-wide text wrapping and return the previous BCPL Boolean.
X43      L     R2,A
         MVC   A,WRAPFLAG
         LTR   R2,R2
         BZ    X43SET
         L     R2,=F'-1'
X43SET   ST    R2,WRAPFLAG
         B     FETCH
X36      L     R2,A
         L     R3,B
         BAL   R14,ICGETBY
         ST    R0,A
         B     FETCH
X37      L     R2,P
         C     R2,STKBASE
         BL    EXBYTE
         L     R3,PROGWORD
         A     R3,=A(PROGCNT-4)
         CR    R2,R3
         BNL   EXBYTE
         SLL   R2,2
         L     R4,16(R2)
         L     R2,A
         L     R3,B
         BAL   R14,ICPUTBY
         B     FETCH
EXFRAME  L     R2,=A(RFRAME)
         B     INTFAULT
EXAPT    L     R2,=A(RAPT)
         B     INTFAULT
EXGLOBAL L     R2,=A(RGLOB)
         B     INTFAULT
EXBYTE   L     R2,=A(RBYADR)
         B     INTFAULT
INTRTN   LM    R6,R9,INTSAVE
         L     R14,INTRETAD
         BR    R14
INTRETAD DS    F
INTSAVE  DS    4F
***********************************************************************
* STRING / BYTE HELPERS
***********************************************************************
STRING37 DS    0H
         ST    R14,STRRET
         STM   R6,R9,STRSAVE
         LR    R8,R2
         LA    R7,STRTEMP
         XC    STRTEMP(32),STRTEMP
         LR    R2,R8
         SR    R3,R3
         BAL   R14,ICGETBY
         LTR   R0,R0
         BZ    STRFAIL
         C     R0,=F'18'
         BH    STRFAIL
* VALIDATE FULL SOURCE SPAN BEFORE COPYING ANY CHARACTER.
         LR    R2,R8
         LR    R3,R0
         BAL   R1,ICBYADR
         LR    R4,R0
         LR    R2,R7
         SR    R3,R3
         BAL   R14,HOSTPUTB
         LA    R6,1
STRLOOP  LR    R2,R8
         SR    R3,R3
         BAL   R14,ICGETBY
         CR    R6,R0
         BH    STRDONE
         LR    R2,R8
         LR    R3,R6
         BAL   R14,ICGETBY
         LR    R3,R0
         SLL   R3,2
         L     R4,ATOE
         L     R4,0(R3,R4)
         LR    R2,R7
         LR    R3,R6
         BAL   R14,HOSTPUTB
         LA    R6,1(R6)
         B     STRLOOP
STRDONE  LR    R0,R7
         B     STRRTN
STRFAIL  SR    R0,R0
STRRTN   LM    R6,R9,STRSAVE
         L     R14,STRRET
         BR    R14
STRRET   DS    F
STRSAVE  DS    4F
STRTEMP  DS    8F
HOSTPUTB STC   R4,0(R3,R2)
         BR    R14
ICGETBY  BAL   R1,ICBYADR
         SR    R0,R0
         IC    R0,0(R5)
         BR    R14
ICPUTBY  BAL   R1,ICBYADR
         STC   R4,0(R5)
         BR    R14
* R2=WORD ADDRESS, R3=BYTE OFFSET. R5=HOST BYTE ADDRESS.
* R1=LOCAL LINK. PRESERVE R0,R2,R3,R4,R14 ON SUCCESS.
* REJECT WRAP AND CROSS-ALLOCATION ACCESS BEFORE SHIFT/ADD.
* GENERIC INTERROR IS TEMPORARY UNTIL COMPLETION PATH IS REWORKED.
ICBYADR  LTR   R3,R3
         BM    EXBYTE
         L     R5,PROGWORD
         CR    R2,R5
         BL    ICBGLOB
         A     R5,=A(PROGCNT)
         CR    R2,R5
         BL    ICBCHK
ICBGLOB  L     R5,G
         CR    R2,R5
         BL    EXBYTE
         A     R5,=A(GLOBCNT)
         CR    R2,R5
         BL    ICBCHK
         A     R5,=F'26'
         CR    R2,R5
         BNL   EXBYTE
ICBCHK   SR    R5,R2
         SLL   R5,2
         CR    R3,R5
         BNL   EXBYTE
         LR    R5,R2
         SLL   R5,2
         AR    R5,R3
         BR    R1
***********************************************************************
* STREAM LAYER / HOST ADAPTER
***********************************************************************
STRMINIT ST    R14,SMIRET
         XC    CURIN,CURIN
         XC    CUROUT,CUROUT
         XC    DYNLIST,DYNLIST
         XC    INTINSD(SDLENGTH),INTINSD
         MVC   INTINSD+SDTYPE(4),=F'1'
         LA    R2,INTINDCB
         ST    R2,INTINSD+SDDCB
         LA    R2,INTINBUF
         ST    R2,INTINSD+SDBUF
         MVC   INTINSD+SDLEN(4),=F'80'
         XC    SYSPRSD(SDLENGTH),SYSPRSD
         MVC   SYSPRSD+SDTYPE(4),=F'3'
         LA    R2,SYSPRDCB
         ST    R2,SYSPRSD+SDDCB
         LA    R2,SYSPOBUF+1
         ST    R2,SYSPRSD+SDBUF
         MVC   SYSPRSD+SDLEN(4),=F'132'
         XC    INTCOSD(SDLENGTH),INTCOSD
         MVC   INTCOSD+SDTYPE(4),=F'4'
         LA    R2,INTCODCB
         ST    R2,INTCOSD+SDDCB
         LA    R2,INTOBUF
         ST    R2,INTCOSD+SDBUF
         MVC   INTCOSD+SDLEN(4),=F'80'
         XC    ICTOKLEN,ICTOKLEN
         XC    ICPEND,ICPEND
         L     R14,SMIRET
         BR    R14
SMIRET   DS    F
***********************************************************************
* FINDINPUT / FINDOUTPUT
***********************************************************************
FINDIN   DS    0H
         ST    R14,FINDIRET
         L     R5,=A(MNAME)
         BALR  R14,R5
         LTR   R0,R0
         BM    FINONE
         BNZ   FIGEN
         BAL   R14,MAKENAME
         LTR   R0,R0
         BZ    FINONE
         LA    R3,FINTAB
FILOOK   L     R5,8(R3)
         LTR   R5,R5
         BZ    FIGEN
         CLC   NAMEBUF(8),0(R3)
         BE    FIMATCH
         LA    R3,12(R3)
         B     FILOOK
FIMATCH  ST    R5,FINDIMAT
         LR    R2,R5
         BAL   R14,OPENSTRM
         L     R2,FINDIMAT
         TM    SDFLAGS+3(R2),X'01'
         BZ    FINONE
         LR    R0,R2
         B     FIRETURN
FIGEN    LA    R3,STGENIN
         BAL   R14,DYNFIND
         B     FIRETURN
FINONE   SR    R0,R0
FIRETURN L     R14,FINDIRET
         BR    R14
FINDIRET DS    F
FINDIMAT DS    F
FINDOUT  DS    0H
         MVI   MEMQUAL,0
         ST    R14,FINDORET
         BAL   R14,MAKENAME
         LTR   R0,R0
         BZ    FONONE
         LA    R3,FOUTTAB
FOLOOK   L     R5,8(R3)
         LTR   R5,R5
         BZ    FOGEN
         CLC   NAMEBUF(8),0(R3)
         BE    FOMATCH
         LA    R3,12(R3)
         B     FOLOOK
FOMATCH  ST    R5,FINDOMAT
         LR    R2,R5
         BAL   R14,OPENSTRM
         L     R2,FINDOMAT
         TM    SDFLAGS+3(R2),X'01'
         BZ    FONONE
         LR    R0,R2
         B     FORETURN
FOGEN    LA    R3,STGENOUT
         BAL   R14,DYNFIND
         B     FORETURN
FONONE   SR    R0,R0
FORETURN L     R14,FINDORET
         BR    R14
FINDORET DS    F
FINDOMAT DS    F
***********************************************************************
* DYNAMIC DDNAME DISCOVERY
***********************************************************************
*
* NAMEBUF HOLDS THE NORMALIZED DDNAME AND R3 HOLDS STGENIN/STGENOUT.
* LIVE ORDINARY STREAM OBJECTS FORM A SINGLY LINKED LIST.  EACH OBJECT
* OWNS ITS DESCRIPTOR, DCB AND 80-BYTE RECORD BUFFER.  A NEW OBJECT IS
* LINKED ONLY AFTER RDJFCB CONFIRMS THAT THE DDNAME IS ALLOCATED.
*
* GETMAIN RC IS DELIBERATELY CONDITIONAL: STORAGE EXHAUSTION RETURNS A
* ZERO FINDINPUT/FINDOUTPUT RESULT RATHER THAN TAKING THE INTERPRETER
* DOWN WITH THE ORDINARY UNCONDITIONAL GETMAIN FAILURE PATH.
*
DYNFIND  DS    0H
         ST    R14,DYFRET
         STM   R6,R9,DYFSAVE
         LR    R8,R3
         CLI   MEMQUAL,1
         BE    DYFALLOC
         L     R6,DYNLIST
DYFSCAN  LTR   R6,R6
         BZ    DYFALLOC
         L     R5,SDTYPE(R6)
         CR    R5,R8
         BNE   DYFNEXT
         CLI   SDMEM(R6),0
         BNE   DYFNEXT
         CLC   SDNAME(8,R6),NAMEBUF
         BE    DYFFOUND
DYFNEXT  L     R6,SDNEXT(R6)
         B     DYFSCAN
DYFFOUND LR    R2,R6
         BAL   R14,OPENSTRM
         B     DYFOPEN
DYFALLOC C     R8,=F'2'
         BE    DYFALIN
         GETMAIN RC,LV=DYNOLEN
         B     DYFALCK
DYFALIN  GETMAIN RC,LV=DYNILEN
DYFALCK  LTR   R15,R15
         BNZ   DYFNONE
         LR    R6,R1
         C     R8,=F'2'
         BE    DYFINIT
* OUTPUT OBJECT
         XC    0(DYNOLEN,R6),0(R6)
         ST    R8,SDTYPE(R6)
         LA    R5,DYDCBOFF(R6)
         ST    R5,SDDCB(R6)
         LA    R4,DYNOBUFO(R6)
         ST    R4,SDBUF(R6)
         MVC   SDLEN(4,R6),=F'80'
         MVC   SDNAME(8,R6),NAMEBUF
         MVC   0(DYNODCBL,R5),DYNODCBT
         MVC   DDNAMOFF(8,R5),NAMEBUF
         B     DYFVERIF
* INPUT OBJECT
DYFINIT XC   0(DYNILEN,R6),0(R6)
         ST    R8,SDTYPE(R6)
         LA    R5,DYDCBOFF(R6)
         ST    R5,SDDCB(R6)
         LA    R4,DYNIBUFO(R6)
         ST    R4,SDBUF(R6)
         MVC   SDLEN(4,R6),=F'80'
         MVC   SDNAME(8,R6),NAMEBUF
         CLI   MEMQUAL,1
         BNE   DYFQSAM
         MVI   SDMEM(R6),1
         L     R4,=A(MEMDCBT)
         MVC   0(MEMDCBL,R5),0(R4)
         B     DYFDD
DYFQSAM  MVC   0(DYNIDCBL,R5),DYNIDCBT
DYFDD    MVC   DDNAMOFF(8,R5),NAMEBUF
DYFVERIF LR   R2,R5
         RDJFCB ((2))
         LTR   R15,R15
         BNZ   DYFBADDD
         CLI   SDMEM(R6),1
         BNE   DYFLINK
         L     R4,=A(GENJFCB)
         TM    98(R4),X'02'
         BNO   DYFBADDD
         CLI   100(R4),X'90'
         BNE   DYFBADDD
         CLC   102(4,R4),=X'00500050'
         BNE   DYFBADDD
DYFLINK  L     R5,DYNLIST
         ST    R5,SDNEXT(R6)
         ST    R6,DYNLIST
         LR    R2,R6
         BAL   R14,OPENSTRM
DYFOPEN  TM    SDFLAGS+3(R6),X'01'
         BZ    DYFOPENF
         CLI   SDMEM(R6),1
         BNE   DYFHANDL
         L     R2,SDDCB(R6)
         L     R5,=A(MPOSIT)
         BALR  R14,R5
         LTR   R15,R15
         BZ    DYFHANDL
         LR    R2,R6
         BAL   R14,CLOSESTR
         B     DYFNONE
DYFHANDL LR    R0,R6
         B     DYFRTN
DYFOPENF LR    R2,R6
         BAL   R14,DYNFREE
         B     DYFNONE
DYFBADDD LR    R1,R6
         C     R8,=F'2'
         BE    DYFFRIN
         FREEMAIN R,LV=DYNOLEN,A=(R1)
         B     DYFNONE
DYFFRIN  FREEMAIN R,LV=DYNILEN,A=(R1)
DYFNONE  SR    R0,R0
DYFRTN   LM    R6,R9,DYFSAVE
         L     R14,DYFRET
         BR    R14
DYFRET   DS    F
DYFSAVE  DS    4F
***********************************************************************
* DYNAMIC STREAM RELEASE
***********************************************************************
*
* R2 IS THE DYNAMIC DESCRIPTOR/OBJECT BASE.  THE DCB MUST ALREADY HAVE
* BEEN CLOSED.  DYNFREE UNLINKS THE OBJECT THEN RETURNS ALL STORAGE.
*
DYNFREE  DS    0H
         ST    R14,DYURET
         STM   R6,R9,DYUSAVE
         LR    R8,R2
         SR    R7,R7
         L     R6,DYNLIST
DYUSCAN  LTR   R6,R6
         BZ    DYURTN
         CR    R6,R8
         BE    DYUFOUND
         LR    R7,R6
         L     R6,SDNEXT(R6)
         B     DYUSCAN
DYUFOUND L     R5,SDNEXT(R6)
         LTR   R7,R7
         BNZ   DYUMID
         ST    R5,DYNLIST
         B     DYUFREL
DYUMID   ST    R5,SDNEXT(R7)
DYUFREL  L     R5,SDTYPE(R8)
         LR    R1,R8
         C     R5,=F'2'
         BE    DYUIN
         FREEMAIN R,LV=DYNOLEN,A=(R1)
         B     DYURTN
DYUIN    FREEMAIN R,LV=DYNILEN,A=(R1)
DYURTN   LM    R6,R9,DYUSAVE
         L     R14,DYURET
         BR    R14
DYURET   DS    F
DYUSAVE  DS    4F
***********************************************************************
* STREAM NAME NORMALIZATION
***********************************************************************
*
* BCPL FINDINPUT/FINDOUTPUT PASS A COUNTED STRING. MVS DDNAME SPACE IS
* AT MOST EIGHT CHARACTERS, SO NORMALIZE VALID REQUESTS TO AN 8-BYTE,
* SPACE-PADDED KEY.
*
MAKENAME DS    0H
         MVC   NAMEBUF(8),=CL8' '
         SR    R3,R3
         IC    R3,0(R2)
         C     R3,=F'8'
         BH    MNFAIL
         LTR   R3,R3
         BZ    MNFAIL
         SR    R4,R4
         LA    R5,NAMEBUF
MNCOPY   CR    R4,R3
         BNL   MNDONE
         SR    R0,R0
         IC    R0,1(R4,R2)
         STC   R0,0(R4,R5)
         LA    R4,1(R4)
         B     MNCOPY
MNDONE   LA    R0,1
         BR    R14
MNFAIL   SR    R0,R0
         BR    R14
SELIN    ST    R2,CURIN
         BR    R14
SELOUT   ST    R2,CUROUT
         BR    R14
HOSTRD   DS    0H
         ST    R14,HREADRET
HRDLOOP  L     R2,CURIN
         LTR   R2,R2
         BZ    HRDEOF
         L     R5,SDFLAGS(R2)
         N     R5,=F'2'
         LTR   R5,R5
         BNZ   HRDEOF
         L     R3,SDPOS(R2)
         L     R4,SDLEN(R2)
         CR    R3,R4
         BL    HRDCHAR
         BE    HRDNL
         BAL   R14,GETREC
         LTR   R0,R0
         BNZ   HRDEOF
         B     HRDLOOP
HRDCHAR  L     R5,SDBUF(R2)
         SR    R0,R0
         IC    R0,0(R3,R5)
         LA    R3,1(R3)
         ST    R3,SDPOS(R2)
         B     HRDRTN
HRDNL    LA    R3,1(R3)
         ST    R3,SDPOS(R2)
         LA    R0,21
         B     HRDRTN
HRDEOF   L     R0,=F'-1'
HRDRTN   L     R14,HREADRET
         BR    R14
HREADRET DS    F
HOSTWR   DS    0H
         ST    R14,HWRRET
         ST    R2,HWRCHAR
         L     R4,CUROUT
         LTR   R4,R4
         BZ    HWRDONE
         L     R5,SDTYPE(R4)
         C     R5,=F'4'
         BNE   HWRNORM
         L     R2,HWRCHAR
         BAL   R14,ICOUTWR
         B     HWRDONE
HWRNORM L    R2,HWRCHAR
         CH    R2,=H'21'
         BE    HWRFLUSH
         L     R3,SDPOS(R4)
         L     R5,SDLEN(R4)
         CR    R3,R5
         BL    HWRSTORE
         L     R5,WRAPFLAG
         LTR   R5,R5
         BZ    HWRDONE
         LR    R2,R4
         BAL   R14,PUTREC
         L     R4,CUROUT
         L     R3,SDPOS(R4)
         L     R2,HWRCHAR
HWRSTORE L     R5,SDBUF(R4)
         STC   R2,0(R3,R5)
         LA    R3,1(R3)
         ST    R3,SDPOS(R4)
         B     HWRDONE
HWRFLUSH LR    R2,R4
         BAL   R14,PUTREC
HWRDONE  L     R14,HWRRET
         BR    R14
HWRRET   DS    F
HWRCHAR  DS    F
WRAPFLAG DC    F'-1'
***********************************************************************
* INTCODE OUTPUT ADAPTER
***********************************************************************
*
* CGI'S WR() USES '/' + NEWLINE AS A SOFT CONTINUATION WHEN ITS
* LOGICAL LINE REACHES COLUMN 71. ICOUTWR SUPPRESSES ONLY THAT TWO-
* CHARACTER SEQUENCE. CHARACTERS ARE ACCUMULATED INTO A TOKEN BUFFER;
* PHYSICAL 80-BYTE RECORDS ARE FORMED ONLY BETWEEN TOKENS.
*
ICOUTWR  DS    0H
         ST    R14,ICWRET
         STM   R6,R9,ICWSAVE
         ST    R2,ICWSAVC
         CLI   ICPEND,1
         BNE   ICWNOPND
         MVI   ICPEND,0
         CH    R2,=H'21'
         BE    ICWRTN
* PENDING SLASH WAS LITERAL: APPEND IT BEFORE CURRENT CHARACTER.
         LA    R2,97
         BAL   R14,ICTOKCHR
         L     R2,ICWSAVC
ICWNOPND STC   R2,ICWTEMP
         CLI   ICWTEMP,C'/'
         BNE   ICWNOTSL
         MVI   ICPEND,1
         B     ICWRTN
ICWNOTSL CH    R2,=H'21'
         BNE   ICWNOTNL
         BAL   R14,ICCOMMIT
         LA    R2,INTCOSD
         BAL   R14,PUTREC
         B     ICWRTN
ICWNOTNL CLI   ICWTEMP,C' '
         BNE   ICWAPPND
         BAL   R14,ICCOMMIT
         B     ICWRTN
ICWAPPND L     R2,ICWSAVC
         BAL   R14,ICTOKCHR
ICWRTN   LM    R6,R9,ICWSAVE
         L     R14,ICWRET
         BR    R14
ICWRET   DS    F
ICWSAVE  DS    4F
ICWSAVC DS   F
ICWTEMP  DS    X
         DS    0F
* APPEND ONE EBCDIC CHARACTER IN R2 TO THE CURRENT TOKEN.
ICTOKCHR L     R3,ICTOKLEN
         C     R3,=F'80'
         BNL   ICTCRTN
         LA    R5,ICTOKBUF
         STC   R2,0(R3,R5)
         LA    R3,1(R3)
         ST    R3,ICTOKLEN
ICTCRTN  BR    R14
* COMMIT CURRENT TOKEN TO THE 80-COLUMN PHYSICAL RECORD. A SINGLE
* SPACE IS INSERTED BETWEEN TOKENS. IF IT WILL NOT FIT, FLUSH FIRST.
ICCOMMIT DS    0H
         ST    R14,ICCRET
         STM   R6,R9,ICCSAVE
         L     R6,ICTOKLEN
         LTR   R6,R6
         BZ    ICCRTN
         LA    R2,INTCOSD
         L     R7,SDPOS(R2)
         LR    R8,R6
         LTR   R7,R7
         BZ    ICCNEED
         LA    R8,1(R8)
ICCNEED  AR    R8,R7
         C     R8,=F'80'
         BNH   ICCCOPY
         BAL   R14,PUTREC
         SR    R7,R7
ICCCOPY  LTR   R7,R7
         BZ    ICCNOSPC
         LA    R5,INTOBUF
         LR    R1,R5
         AR    R1,R7
         MVI   0(R1),C' '
         LA    R7,1(R7)
ICCNOSPC SR    R8,R8
         LA    R4,ICTOKBUF
         LA    R5,INTOBUF
ICCLOOP  CR    R8,R6
         BNL   ICCDONE
         SR    R3,R3
         IC    R3,0(R8,R4)
         STC   R3,0(R7,R5)
         LA    R8,1(R8)
         LA    R7,1(R7)
         B     ICCLOOP
ICCDONE  LA    R2,INTCOSD
         ST    R7,SDPOS(R2)
         XC    ICTOKLEN,ICTOKLEN
ICCRTN   LM    R6,R9,ICCSAVE
         L     R14,ICCRET
         BR    R14
ICCRET   DS    F
ICCSAVE  DS    4F
ENDREAD  DS    0H
         ST    R14,ERRET
         L     R2,CURIN
         LTR   R2,R2
         BZ    ERDONE
         BAL   R14,CLOSESTR
ERDONE   XC    CURIN,CURIN
         L     R14,ERRET
         BR    R14
ERRET    DS    F
ENDWRITE DS    0H
         ST    R14,EWRET
         L     R2,CUROUT
         LTR   R2,R2
         BZ    EWDONE
         L     R5,SDTYPE(R2)
         C     R5,=F'4'
         BNE   EWNORMAL
* A TRAILING PENDING SLASH WAS NOT FOLLOWED BY NEWLINE: PRESERVE IT.
         CLI   ICPEND,1
         BNE   EWICCOM
         MVI   ICPEND,0
         LA    R2,97
         BAL   R14,ICTOKCHR
EWICCOM  BAL   R14,ICCOMMIT
         LA    R2,INTCOSD
         L     R3,SDPOS(R2)
         LTR   R3,R3
         BZ    EWCLOSE
         BAL   R14,PUTREC
         B     EWCLOSE
EWNORMAL L     R3,SDPOS(R2)
         LTR   R3,R3
         BZ    EWCLOSE
         BAL   R14,PUTREC
EWCLOSE  L     R2,CUROUT
         BAL   R14,CLOSESTR
EWDONE   XC    CUROUT,CUROUT
         L     R14,EWRET
         BR    R14
EWRET    DS    F
WRITES   DS    0H
         ST    R14,WSRET
         STM   R6,R9,WSSAVE
         LR    R7,R2
         SR    R6,R6
         IC    R6,0(R7)
         SR    R8,R8
WSLOOP   CR    R8,R6
         BNL   WSDONE
         SR    R2,R2
         IC    R2,1(R8,R7)
         BAL   R14,HOSTWR
         LA    R8,1(R8)
         B     WSLOOP
WSDONE   LM    R6,R9,WSSAVE
         L     R14,WSRET
         BR    R14
WSRET    DS    F
WSSAVE   DS    4F
WRITEF   DS    0H
         ST    R14,WFRET
         STM   R6,R9,WFSAVE
         ST    R3,WFARG1
         ST    R4,WFARG2
         ST    R5,WFARG3
         LR    R6,R2
         SR    R7,R7
         IC    R7,0(R6)
         SR    R8,R8
         SR    R9,R9
WFLOOP   CR    R8,R7
         BNL   WFDONE
         SR    R2,R2
         IC    R2,1(R8,R6)
         LA    R8,1(R8)
         STC   R2,WFCHAR
         CLI   WFCHAR,C'%'
         BE    WFPCT
         BAL   R14,HOSTWR
         B     WFLOOP
WFPCT    CR    R8,R7
         BNL   WFPCTLIT
         SR    R2,R2
         IC    R2,1(R8,R6)
         LA    R8,1(R8)
         STC   R2,WFCHAR
         CLI   WFCHAR,C'N'
         BE    WFNUMCV
         CLI   WFCHAR,C'C'
         BE    WFCHRCV
WFPCTUNK LA    R2,108
         BAL   R14,HOSTWR
         SR    R2,R2
         IC    R2,WFCHAR
         BAL   R14,HOSTWR
         B     WFLOOP
WFPCTLIT LA    R2,108
         BAL   R14,HOSTWR
         B     WFLOOP
WFNUMCV  BAL   R14,WFGETARG
         LR    R2,R0
         BAL   R14,WFNUMBER
         B     WFLOOP
WFCHRCV  BAL   R14,WFGETARG
         LR    R2,R0
         BAL   R14,HOSTWR
         B     WFLOOP
WFDONE   LM    R6,R9,WFSAVE
         L     R14,WFRET
         BR    R14
WFRET    DS    F
WFSAVE   DS    4F
WFARG1   DS    F
WFARG2   DS    F
WFARG3   DS    F
WFCHAR   DS    X
         DS    0F
WFGETARG C     R9,=F'0'
         BE    WFGA1
         C     R9,=F'1'
         BE    WFGA2
         C     R9,=F'2'
         BE    WFGA3
         SR    R0,R0
         B     WFGARTN
WFGA1    L     R0,WFARG1
         B     WFGARTN
WFGA2    L     R0,WFARG2
         B     WFGARTN
WFGA3    L     R0,WFARG3
WFGARTN  LA    R9,1(R9)
         BR    R14
WFNUMBER ST    R14,WFNRET
         XC    WFNNEG,WFNNEG
         LTR   R2,R2
         BZ    WFNZERO
         BM    WFNISNEG
         LCR   R2,R2
         B     WFNSET
WFNISNEG MVI   WFNNEG,1
WFNSET   ST    R2,WFNVAL
         LA    R5,WFNBUF+12
         ST    R5,WFNEND
WFNDIG   BCTR  R5,0
         L     R3,WFNVAL
         LR    R2,R3
         SRA   R2,31
         D     R2,=F'10'
         ST    R3,WFNVAL
         LCR   R4,R2
         A     R4,=F'240'
         STC   R4,0(R5)
         LTR   R3,R3
         BNZ   WFNDIG
         CLI   WFNNEG,1
         BNE   WFNOUT
         BCTR  R5,0
         MVI   0(R5),C'-'
         B     WFNOUT
WFNZERO  LA    R5,WFNBUF+11
         MVI   0(R5),C'0'
         LA    R1,WFNBUF+12
         ST    R1,WFNEND
WFNOUT   ST    R5,WFNPOS
WFNPUT   L     R5,WFNPOS
         C     R5,WFNEND
         BNL   WFNRTN
         SR    R2,R2
         IC    R2,0(R5)
         BAL   R14,HOSTWR
         L     R5,WFNPOS
         LA    R5,1(R5)
         ST    R5,WFNPOS
         B     WFNPUT
WFNRTN   L     R14,WFNRET
         BR    R14
         DS    0F
WFNRET   DS    F
WFNVAL   DS    F
WFNPOS   DS    F
WFNEND   DS    F
WFNNEG   DS    X
         DS    0F
WFNBUF   DS    CL12
OPENSTRM DS    0H
         ST    R14,OSRET
         ST    R2,OSCUR
         L     R5,SDFLAGS(R2)
         N     R5,=F'1'
         LTR   R5,R5
         BNZ   OSRETURN
         L     R5,SDTYPE(R2)
         C     R5,=F'1'
         BE    OSINTIN
         C     R5,=F'2'
         BE    OSGENIN
         C     R5,=F'3'
         BE    OSSYSPR
         C     R5,=F'4'
         BE    OSINTCO
         C     R5,=F'5'
         BE    OSGENOUT
         B     OSRETURN
OSINTIN  OPEN  (INTINDCB,(INPUT))
         B     OSOPENED
OSGENIN  L     R2,OSCUR
         L     R2,SDDCB(R2)
         OPEN  ((2),(INPUT))
         B     OSOPENED
OSSYSPR  OPEN  (SYSPRDCB,(OUTPUT))
         B     OSOPENED
OSINTCO  OPEN  (INTCODCB,(OUTPUT))
         XC    ICTOKLEN,ICTOKLEN
         XC    ICPEND,ICPEND
         B     OSOPENED
OSGENOUT L     R2,OSCUR
         L     R2,SDDCB(R2)
         OPEN  ((2),(OUTPUT))
OSOPENED L     R2,OSCUR
         L     R5,SDDCB(R2)
         TM    48(R5),X'10'
         BZ    OSRETURN
         L     R5,SDFLAGS(R2)
         O     R5,=F'1'
         N     R5,=F'-3'
         ST    R5,SDFLAGS(R2)
         L     R5,SDTYPE(R2)
         C     R5,=F'3'
         BE    OSOUTPUT
         C     R5,=F'4'
         BE    OSOUTPUT
         C     R5,=F'5'
         BE    OSOUTPUT
         L     R5,SDLEN(R2)
         LA    R5,1(R5)
         ST    R5,SDPOS(R2)
         B     OSRETURN
OSOUTPUT XC    SDPOS(4,R2),SDPOS(R2)
OSRETURN L     R14,OSRET
         BR    R14
OSRET    DS    F
OSCUR    DS    F
GETREC   DS    0H
         ST    R14,GRRET
         ST    R2,GRCUR
         L     R5,SDTYPE(R2)
         C     R5,=F'1'
         BE    GRINTIN
         C     R5,=F'2'
         BE    GRGENIN
         B     GREOF
GRINTIN  GET   INTINDCB,INTINBUF
         B     GROK
GRGENIN  L     R2,GRCUR
         CLI   SDMEM(R2),1
         BE    GRMEM
         L     R3,SDBUF(R2)
         L     R2,SDDCB(R2)
         GET   (2),(3)
         B     GROK
GRMEM    L     R3,SDBUF(R2)
         L     R2,SDDCB(R2)
         L     R5,=A(MREAD)
         BALR  R14,R5
         LTR   R0,R0
         BNZ   GENIEOF
GROK     L     R2,GRCUR
         XC    SDPOS(4,R2),SDPOS(R2)
         MVC   SDLEN(4,R2),=F'80'
* CBR.8 D8: HISTORICAL TRIMINPUT DEFAULT. FOR GENERIC CHARACTER
* INPUT (SDTYPE 2, INCLUDING MEMBERS) SDLEN BECOMES THE LENGTH
* WITHOUT TRAILING EBCDIC BLANKS; RDCH THEN SUPPLIES NEWLINE THERE.
* READREC AND THE INTIN IMAGE READER DO NOT USE THIS LENGTH.
         L     R5,SDTYPE(R2)
         C     R5,=F'2'
         BNE   GRTRIMD
         L     R3,SDBUF(R2)
         LA    R5,80
GRTRIM   LTR   R5,R5
         BZ    GRTRIMS
         BCTR  R5,0
         SR    R0,R0
         IC    R0,0(R5,R3)
         CH    R0,=H'64'
         BE    GRTRIM
         LA    R5,1(R5)
GRTRIMS  ST    R5,SDLEN(R2)
GRTRIMD  DS    0H
         SR    R0,R0
         L     R14,GRRET
         BR    R14
GREOF    LA    R0,1
         L     R14,GRRET
         BR    R14
GRRET    DS    F
GRCUR    DS    F
INTIEOF  L     R2,GRCUR
         L     R5,SDFLAGS(R2)
         O     R5,=F'2'
         ST    R5,SDFLAGS(R2)
         B     GREOF
GENIEOF  L     R2,GRCUR
         L     R5,SDFLAGS(R2)
         O     R5,=F'2'
         ST    R5,SDFLAGS(R2)
         B     GREOF
PUTREC   DS    0H
         ST    R14,PRRET
         ST    R2,PRCUR
         L     R5,SDTYPE(R2)
         C     R5,=F'4'
         BE    PRINTCO
         C     R5,=F'5'
         BE    PRGENOUT
         C     R5,=F'3'
         BNE   PRRETURN
         L     R3,SDPOS(R2)
         C     R3,=F'132'
         BNL   PRPUT
         L     R5,SDBUF(R2)
PRPAD    C     R3,=F'132'
         BNL   PRPUT
         LR    R1,R5
         AR    R1,R3
         MVI   0(R1),C' '
         LA    R3,1(R3)
         B     PRPAD
PRPUT    MVI   SYSPOBUF,C' '
         PUT   SYSPRDCB,SYSPOBUF
         L     R2,PRCUR
         XC    SDPOS(4,R2),SDPOS(R2)
         B     PRRETURN
PRINTCO  L     R3,SDPOS(R2)
         LTR   R3,R3
         BZ    PRRETURN
         LA    R5,INTOBUF
PRICPAD  C     R3,=F'80'
         BNL   PRICPUT
         LR    R1,R5
         AR    R1,R3
         MVI   0(R1),C' '
         LA    R3,1(R3)
         B     PRICPAD
PRICPUT  PUT   INTCODCB,INTOBUF
         L     R2,PRCUR
         XC    SDPOS(4,R2),SDPOS(R2)
         B     PRRETURN
PRGENOUT L     R3,SDPOS(R2)
         LTR   R3,R3
         BZ    PRRETURN
         L     R5,SDBUF(R2)
PRGOPAD  C     R3,=F'80'
         BNL   PRGOPUT
         LR    R1,R5
         AR    R1,R3
         MVI   0(R1),C' '
         LA    R3,1(R3)
         B     PRGOPAD
PRGOPUT  L     R2,PRCUR
         L     R3,SDBUF(R2)
         L     R2,SDDCB(R2)
         PUT   (2),(3)
         L     R2,PRCUR
         XC    SDPOS(4,R2),SDPOS(R2)
PRRETURN L     R14,PRRET
         BR    R14
PRRET    DS    F
PRCUR    DS    F
CLOSESTR DS    0H
         ST    R14,CSRET
         ST    R2,CSCUR
         L     R5,SDFLAGS(R2)
         N     R5,=F'1'
         LTR   R5,R5
         BZ    CSRETURN
         L     R5,SDTYPE(R2)
         C     R5,=F'1'
         BE    CSINTIN
         C     R5,=F'2'
         BE    CSGENIN
         C     R5,=F'3'
         BE    CSSYSPR
         C     R5,=F'4'
         BE    CSINTCO
         C     R5,=F'5'
         BE    CSGENOUT
         B     CSRETURN
CSINTIN  CLOSE (INTINDCB)
         B     CSCLOSED
CSGENIN  L     R2,CSCUR
         L     R2,SDDCB(R2)
         CLOSE ((2))
         B     CSDYNCK
CSSYSPR  CLOSE (SYSPRDCB)
         B     CSCLOSED
CSINTCO  CLI   ICPEND,1
         BNE   CSICCOM
         MVI   ICPEND,0
         LA    R2,97
         BAL   R14,ICTOKCHR
CSICCOM  BAL   R14,ICCOMMIT
         LA    R2,INTCOSD
         L     R3,SDPOS(R2)
         LTR   R3,R3
         BZ    CSICCLOS
         BAL   R14,PUTREC
CSICCLOS CLOSE (INTCODCB)
         B     CSCLOSED
CSGENOUT L     R2,CSCUR
         L     R3,SDPOS(R2)
         LTR   R3,R3
         BZ    CSGOCLOS
         BAL   R14,PUTREC
CSGOCLOS L     R2,CSCUR
         L     R2,SDDCB(R2)
         CLOSE ((2))
CSDYNCK  L     R2,CSCUR
         L     R5,SDDCB(R2)
         TM    48(R5),X'10'
         BO    CSFAIL
         BAL   R14,DYNFREE
         B     CSRETURN
CSCLOSED L     R2,CSCUR
         L     R5,SDDCB(R2)
         TM    48(R5),X'10'
         BO    CSFAIL
         XC    SDFLAGS(4,R2),SDFLAGS(R2)
         B     CSRETURN
CSFAIL   MVC   EXITRC,=F'16'
         MVC   EXITPH,=A(PHCLEAN)
         MVC   EXITWHY,=A(RCLOSE)
         CLI   CLEANING,1
         BNE   MAINEND
CSRETURN L     R14,CSRET
         BR    R14
CSRET    DS    F
CSCUR    DS    F
CLOSEALL DS    0H
         ST    R14,CARET
         LA    R2,INTINSD
         BAL   R14,CLOSESTR
         LA    R2,INTCOSD
         BAL   R14,CLOSESTR
CACLOOP  L     R2,DYNLIST
         LTR   R2,R2
         BZ    CADONE
         ST    R2,CACUR
         BAL   R14,CLOSESTR
         L     R2,DYNLIST
         C     R2,CACUR
         BE    CADONE
         B     CACLOOP
CADONE   L     R14,CARET
         BR    R14
CARET    DS    F
CACUR    DS    F
***********************************************************************
* MAPSTORE - V13 RECONSTRUCTED POSTMORTEM DIAGNOSTIC
***********************************************************************
MAPSTORE DS    0H
         ST    R14,MSRET
         STM   R6,R9,MSSAVE
         L     R2,SYSPRINT
         BAL   R14,SELOUT
         L     R2,=A(MSHEAD)
         BAL   R14,WRITES
         L     R2,=A(MSREG1)
         L     R3,MSA
         L     R4,MSB
         L     R5,MSC
         BAL   R14,WRITEF
         L     R2,=A(MSREG2)
         L     R3,MSD
         L     R4,MSP
         L     R5,MSW
         BAL   R14,WRITEF
         L     R2,=A(MSCYCMSG)
         L     R3,MSCYC
         BAL   R14,WRITEF
         L     R2,=A(MSFRMH)
         BAL   R14,WRITES
         L     R6,MSP
         SR    R7,R7
MSFLOOP C     R7,=F'16'
         BNL   MSFEND
         L     R8,STKBASE
         CR    R6,R8
         BNH   MSFEND
         L     R8,PROGWORD
         CR    R6,R8
         BL    MSFBAD
         LR    R9,R8
         L     R9,PROGEND
         S     R9,=F'3'
         CR    R6,R9
         BH    MSFBAD
         ST    R6,MSCURP
         LR    R1,R6
         SLL   R1,2
         L     R8,0(R1)
         ST    R8,MSPREVP
         L     R9,4(R1)
         L     R5,8(R1)
         ST    R5,MSP2
         L     R2,=A(MSFRAME1)
         LR    R3,R7
         LR    R4,R6
         BAL   R14,WRITEF
         L     R2,=A(MSFRAME2)
         L     R3,MSPREVP
         LR    R4,R9
         BAL   R14,WRITEF
         L     R2,=A(MSFRAME3)
         L     R3,MSP2
         BAL   R14,WRITEF
         L     R8,MSPREVP
         L     R9,MSCURP
         CR    R8,R9
         BNL   MSFBAD
         LR    R6,R8
         LA    R7,1(R7)
         B     MSFLOOP
MSFBAD  L     R2,=A(MSBADFR)
         LR    R3,R6
         BAL   R14,WRITEF
MSFEND  L     R2,=A(MSGLOBH)
         BAL   R14,WRITES
         SR    R6,R6
MSGLOOP C     R6,=F'699'
         BH    MSGDONE
         L     R8,=A(GUSED)
         AR    R8,R6
         CLI   0(R8),1
         BNE   MSGNEXT
         L     R8,GLOBBASE
         LR    R9,R6
         SLL   R9,2
         L     R4,0(R9,R8)
         L     R2,=A(MSGLOB)
         LR    R3,R6
         BAL   R14,WRITEF
MSGNEXT LA    R6,1(R6)
         B     MSGLOOP
MSGDONE L     R2,=A(MSEND)
         BAL   R14,WRITES
         LM    R6,R9,MSSAVE
         L     R14,MSRET
         BR    R14
MSRET    DS    F
MSSAVE   DS    4F
MSCURP   DS    F
MSPREVP  DS    F
MSP2     DS    F
***********************************************************************
* V17/V19 RECENT-INSTRUCTION TRACE
***********************************************************************
*
* EACH OF SIXTY-FOUR 28-BYTE SLOTS HOLDS:
*   CYCCNT, C-BEFORE, W, D-AFTER-DECODE, A, B, P
* TRIDX NAMES THE NEXT SLOT TO BE WRITTEN.
* TRCOUNT IS THE NUMBER OF VALID SLOTS, CAPPED AT 64.
* THE RING ITSELF IS HOST STORAGE FROM GETMAIN, NOT BCPL PROGVEC.
* INTERPRETER STATE IS UNCHANGED; R1-R5 ARE VOLATILE HERE.
*
TRRECORD DS    0H
         L     R1,TRIDX
         LR    R2,R1
         SLL   R2,4
         LR    R3,R1
         SLL   R3,3
         AR    R2,R3
         LR    R3,R1
         SLL   R3,2
         AR    R2,R3
         L     R1,TRBASE
         AR    R1,R2
         L     R2,CYCCNT
         ST    R2,0(R1)
         L     R2,C
         L     R3,W
         LR    R4,R3
         N     R4,=F'512'
         LTR   R4,R4
         BZ    TRSHORT
         BCTR  R2,0
TRSHORT  BCTR  R2,0
         ST    R2,4(R1)
         ST    R3,8(R1)
         L     R2,D
         ST    R2,12(R1)
         L     R2,A
         ST    R2,16(R1)
         L     R2,B
         ST    R2,20(R1)
         L     R2,P
         ST    R2,24(R1)
         L     R2,TRIDX
         LA    R2,1(R2)
         N     R2,=F'63'
         ST    R2,TRIDX
         L     R1,TRCOUNT
         C     R1,=F'64'
         BNL   TRRRET
         LA    R1,1(R1)
         ST    R1,TRCOUNT
TRRRET   BR    R14
*
* PRINT CURRENT STATE AND THE VALID RECENT-INSTRUCTION RING ENTRIES.
* WHEN FULL, TRIDX IDENTIFIES THE OLDEST SLOT. PRINT OLDEST TO NEWEST.
* USED BY BOTH OP1BAD AND THE GENERIC INTERROR PATH.
*
TRDUMP   DS    0H
         ST    R14,TRDRET
         STM   R6,R9,TRDSAVE
         L     R2,SYSPRINT
         BAL   R14,SELOUT
         L     R2,=A(TRHEAD)
         BAL   R14,WRITES
         L     R2,=A(TRCURH)
         BAL   R14,WRITES
         L     R3,C
         LR    R4,R3
         S     R4,PROGWORD
         L     R5,CYCCNT
         L     R2,=A(TRCUR1)
         BAL   R14,WRITEF
         L     R3,A
         L     R4,B
         L     R5,D
         L     R2,=A(TRCUR2)
         BAL   R14,WRITEF
         L     R3,P
         L     R4,W
         L     R2,=A(TRCUR3)
         BAL   R14,WRITEF
         L     R2,=A(TRHIST)
         BAL   R14,WRITES
         SR    R6,R6
TRDLOOP  L     R7,TRCOUNT
         CR    R6,R7
         BNL   TRDDONE
         C     R7,=F'64'
         BL    TRDSLOT
         L     R7,TRIDX
         AR    R7,R6
         N     R7,=F'63'
         B     TRDHAVE
TRDSLOT  LR    R7,R6
TRDHAVE  LR    R8,R7
         SLL   R8,4
         LR    R9,R7
         SLL   R9,3
         AR    R8,R9
         LR    R9,R7
         SLL   R9,2
         AR    R8,R9
         L     R9,TRBASE
         AR    R9,R8
         L     R2,=A(TRLINE0)
         LR    R3,R6
         L     R4,0(R9)
         L     R5,4(R9)
         BAL   R14,WRITEF
         L     R3,4(R9)
         S     R3,PROGWORD
         L     R4,8(R9)
         L     R5,12(R9)
         L     R2,=A(TRLINE1)
         BAL   R14,WRITEF
         L     R3,16(R9)
         L     R4,20(R9)
         L     R5,24(R9)
         L     R2,=A(TRLINE2)
         BAL   R14,WRITEF
         L     R7,TRCOUNT
         BCTR  R7,0
         CR    R6,R7
         BNE   TRDNEXT
         L     R2,=A(TRLAST)
         BAL   R14,WRITES
TRDNEXT  LA    R6,1(R6)
         B     TRDLOOP
TRDDONE  L     R2,=A(TREND)
         BAL   R14,WRITES
         LM    R6,R9,TRDSAVE
         L     R14,TRDRET
         BR    R14
TRDRET   DS    F
TRDSAVE  DS    4F
***********************************************************************
* INTEGER HELPERS
***********************************************************************
DIVINT   L     R3,B
         LR    R2,R3
         SRA   R2,31
         D     R2,A
         LR    R0,R3
         BR    R14
REMINT   L     R3,B
         LR    R2,R3
         SRA   R2,31
         D     R2,A
         LR    R0,R2
         BR    R14
SHLINT   L     R0,B
         L     R1,A
         SLL   R0,0(R1)
         BR    R14
SHRINT   L     R0,B
         L     R1,A
         SRL   R0,0(R1)
         BR    R14
         LTORG
***********************************************************************
* GLOBALS / STREAMS / DCB / TABLES
***********************************************************************
         DS    0F
SYSPRINT DS    F
SOURCE   DS    F
EXPLIST  DS    F
EXPTEXT  DS    F
EXPLEN   DS    F
ETOA     DS    F
ATOE     DS    F
LABBASE  DS    F
GLOBBASE DS    F
PROGBASE DS    F
PROGWORD DS    F
LABV     DS    F
G        DS    F
P        DS    F
CH       DS    X
CHEOF    DS    X
         DS    0F
CYCCNT   DS    F
CP       DS    F
A        DS    F
B        DS    F
C        DS    F
D        DS    F
W        DS    F
FVAR     DS    F
CURIN    DS    F
CUROUT   DS    F
DYNLIST  DS    F
STKBASE  DS    F
MSA      DS    F
MSB      DS    F
MSC      DS    F
MSD      DS    F
MSP      DS    F
MSW      DS    F
MSCYC    DS    F
TRIDX    DS    F
TRCOUNT  DS    F
TRBASE   DS    F
         DS    0F
INTINSD  DS    CL32
SYSPRSD  DS    CL32
INTCOSD  DS    CL32
ICTOKLEN DS    F
ICPEND   DS    X
         DS    0F
INTINDCB DCB   DDNAME=INTIN,DSORG=PS,MACRF=GM,EODAD=INTIEOF
SYSPRDCB DCB   DDNAME=SYSPRINT,DSORG=PS,MACRF=PM
INTCODCB DCB   DDNAME=INTCODE,DSORG=PS,MACRF=PM
INTINBUF DS    CL80
SYSPOBUF DS    CL133
INTOBUF  DS    CL80
ICTOKBUF DS    CL80
***********************************************************************
* DYNAMIC DISCOVERED STREAM TEMPLATES
***********************************************************************
*
* ONLY TWO DCB TEMPLATES REMAIN STATIC.  EVERY ORDINARY LIVE STREAM
* GETS A COPY OF THE APPROPRIATE TEMPLATE INSIDE ITS GETMAIN OBJECT.
* GENEXL/GENJFCB ARE SHARED SCRATCH FOR THE SERIAL RDJFCB DISCOVERY
* PATH; ICINT IS SINGLE-THREADED.
*
DYNIDCBT DCB   DDNAME=DYNI,DSORG=PS,MACRF=GM,EODAD=GENIEOF,EXLST=GENEXL
DYNIDCBE EQU   *
DYNIDCBL EQU   DYNIDCBE-DYNIDCBT
DYNIBUFO EQU   DYDCBOFF+128
DYNILEN  EQU   DYNIBUFO+80
DYNODCBT DCB   DDNAME=DYNO,DSORG=PS,MACRF=PM,EXLST=GENEXL
DYNODCBE EQU   *
DYNODCBL EQU   DYNODCBE-DYNODCBT
DYNOBUFO EQU   DYDCBOFF+DYNODCBL
DYNOLEN  EQU   DYNOBUFO+80
         DS    0F
MEMQUAL  DC    X'00'
         DS    0F
GENEXL   DC    X'87',AL3(GENJFCB)
         DS    0F
INITCODE DC    X'00001401'
         DC    X'0000C002'
         DC    X'0000E016'
* KEEP DIRECT STREAM DATA WITHIN THE THREE USING REGIONS.
         DS    0F
FINTAB   DC    CL8'INTIN',A(INTINSD)
         DC    CL8' ',A(0)
FOUTTAB  DC    CL8'SYSPRINT',A(SYSPRSD)
         DC    CL8'INTCODE',A(INTCOSD)
         DC    CL8' ',A(0)
NAMEBUF  DS    CL8
SYSPRNAM DC    AL1(8),C'SYSPRINT'
INTCONAM DC    AL1(7),C'INTCODE'
INTINNAM DC    AL1(5),C'INTIN'
SYSINNAM DC    AL1(5),C'SYSIN'
         DS    0F
ENTERMSG DC    AL1(23),C'INTCODE SYSTEM ENTERED',X'15'
RPTPSIZE DC    AL1(33),C'    PROGRAM SIZE      = '
         DC    C'%N WORDS',X'15'
RPTPCAP  DC    AL1(33),C'    PROGVEC CAPACITY  = '
         DC    C'%N WORDS',X'15'
RPTFREE  DC    AL1(33),C'    FREE STACK/WORK   = '
         DC    C'%N WORDS',X'15'
RPTSBAS  DC    AL1(27),C'    STACKBASE         = %N',X'15'
RPTSEND  DC    AL1(27),C'    STACKEND          = %N',X'15'
RPTGCAP  DC    AL1(46),C'    GLOBAL CAPACITY   = 700 WORDS,'
         DC    C' G!0..G!699',X'15'
RPTGUSE  DC    AL1(27),C'    GLOBALS USED      = %N',X'15'
RPTHIGH  DC    AL1(29),C'    HIGHEST GLOBAL    = G!%N',X'15'
RPTNONE  DC    AL1(29),C'    HIGHEST GLOBAL    = NONE',X'15'
RPTBLNK  DC    AL1(1),X'15'
BADCHMSG DC    AL1(21),X'15',C'BAD CH %C AT P = %N',X'15'
BADCDMSG DC    AL1(20),X'15',C'BAD CODE AT P = %N',X'15'
UNSETMSG DC    AL1(10),C'L%N UNSET',X'15'
ALSETMSG DC    AL1(32),C'L%N ALREADY SET TO %N AT P = %N',X'15'
INTEMSG  DC    AL1(25),X'15',C'INTCODE ERROR AT C = %N',X'15'
EXECMSG  DC    AL1(35),X'15',X'15'
         DC    C'EXECUTION CYCLES = %N, CODE = %N',X'15'
TRHEAD   DC    AL1(40),X'15'
         DC    C'*** ICINT RECENT INSTRUCTION TRACE ***',X'15'
TRCURH   DC    AL1(14),C'CURRENT STATE',X'15'
TRCUR1   DC    AL1(31),C'    C=%N C-OFFSET=%N CYCLES=%N',X'15'
TRCUR2   DC    AL1(19),C'    A=%N B=%N D=%N',X'15'
TRCUR3   DC    AL1(14),C'    P=%N W=%N',X'15'
TRHIST   DC    AL1(39),C'RECENT INSTRUCTIONS - OLDEST TO NEWEST',X'15'
TRLINE0  DC    AL1(22),C'    #%N CYCLE=%N C=%N',X'15'
TRLINE1  DC    AL1(31),C'         C-OFFSET=%N W=%N D=%N',X'15'
TRLINE2  DC    AL1(24),C'         A=%N B=%N P=%N',X'15'
TRLAST   DC    AL1(26),C'         <== LAST DECODED',X'15'
TREND    DC    AL1(24),C'*** END ICINT TRACE ***',X'15'
MSHEAD   DC    AL1(24),X'15',C'*** ICINT MAPSTORE ***',X'15'
MSREG1   DC    AL1(15),C'A=%N B=%N C=%N',X'15'
MSREG2   DC    AL1(15),C'D=%N P=%N W=%N',X'15'
MSCYCMSG DC    AL1(10),C'CYCLES=%N',X'15'
MSFRMH   DC    AL1(12),C'CALL FRAMES',X'15'
MSFRAME1 DC    AL1(14),C'FRAME %N P=%N',X'15'
MSFRAME2 DC    AL1(18),C'  OLDP=%N RETC=%N',X'15'
MSFRAME3 DC    AL1(9),C'  P!2=%N',X'15'
MSBADFR  DC    AL1(22),C'FRAME CHAIN BAD AT %N',X'15'
MSGLOBH  DC    AL1(13),C'USED GLOBALS',X'15'
MSGLOB   DC    AL1(10),C'G!%N = %N',X'15'
MSEND    DC    AL1(21),C'*** END MAPSTORE ***',X'15'
         LTORG
         DS    0F
CMTABLE  DC    A(CMSUCC),A(0),A(CMPROG),A(CMINT),A(CMHOST)
CMHEAD   DC    AL1(25),C'ICINT20 COMPLETION CLASS='
CMSUCC   DC    AL1(7),C'SUCCESS'
CMPROG   DC    AL1(7),C'PROGRAM'
CMINT    DC    AL1(11),C'INTERPRETER'
CMHOST   DC    AL1(4),C'HOST'
CMPHASE  DC    AL1(7),C' PHASE='
CMRC     DC    AL1(6),C' RC=%N'
CMRESULT DC    AL1(10),C' RESULT=%N'
CMNONE   DC    AL1(12),C' RESULT=NONE'
CMREASON DC    AL1(8),C' REASON='
PHINIT   DC    AL1(14),C'INITIALIZATION'
PHLOAD   DC    AL1(4),C'LOAD'
PHEXEC   DC    AL1(9),C'EXECUTION'
RNONE    DC    AL1(4),C'NONE'
RALLOC   DC    AL1(10),C'ALLOCATION'
RINPUT   DC    AL1(15),C'REQUIRED_STREAM'
RCAP     DC    AL1(15),C'LOADER_CAPACITY'
RNUM     DC    AL1(16),C'DECIMAL_OVERFLOW'
RDIG     DC    AL1(14),C'MISSING_DIGITS'
RBYTE    DC    AL1(10),C'BYTE_RANGE'
RGLOB    DC    AL1(12),C'GLOBAL_INDEX'
RLABEL   DC    AL1(11),C'LABEL_INDEX'
RDUP     DC    AL1(15),C'DUPLICATE_LABEL'
RUNSET   DC    AL1(16),C'UNRESOLVED_LABEL'
RTOKEN   DC    AL1(9),C'BAD_TOKEN'
RGSYN    DC    AL1(13),C'GLOBAL_SYNTAX'
RINST    DC    AL1(23),C'UNSUPPORTED_INSTRUCTION'
RSTORE   DC    AL1(12),C'STORE_BOUNDS'
RFRAME   DC    AL1(12),C'FRAME_BOUNDS'
RAPT     DC    AL1(14),C'APTOVEC_BOUNDS'
RFIX     DC    AL1(16),C'RELOCATION_CHAIN'
RBYADR   DC    AL1(12),C'BYTE_ADDRESS'
PHCLEAN  DC    AL1(7),C'CLEANUP'
RPARM    DC    AL1(12),C'INVALID_PARM'
RCLOSE   DC    AL1(13),C'CLOSE_FAILURE'
* RDJFCB reaches this area through the GENEXL address field.
         DS    0D
GENJFCB  DS    CL176
ATOETAB  DC    F'-1'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'0',F'5',F'21',F'0',F'12',F'0',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'64',F'90',F'127',F'123',F'91',F'108',F'80',F'125'
         DC    F'77',F'93',F'92',F'78',F'107',F'96',F'75',F'97'
         DC    F'240',F'241',F'242',F'243'
         DC    F'244',F'245',F'246',F'247'
         DC    F'248',F'249',F'122',F'94'
         DC    F'76',F'126',F'110',F'111'
         DC    F'124',F'193',F'194',F'195'
         DC    F'196',F'197',F'198',F'199'
         DC    F'200',F'201',F'209',F'210'
         DC    F'211',F'212',F'213',F'214'
         DC    F'215',F'216',F'217',F'226'
         DC    F'227',F'228',F'229',F'230'
* HERC/TK5 HOST ADAPT: ASCII '\' -> EBCDIC X'E0', NOT MR10 X'62'.
         DC    F'231',F'232',F'233',F'66'
         DC    F'224',F'67',F'101',F'102'
         DC    F'64',F'129',F'130',F'131'
         DC    F'132',F'133',F'134',F'135'
         DC    F'136',F'137',F'145',F'146'
         DC    F'147',F'148',F'149',F'150'
         DC    F'151',F'152',F'153',F'162'
         DC    F'163',F'164',F'165',F'166'
         DC    F'167',F'168',F'169',F'64'
         DC    F'79',F'64',F'95',F'255'
* Address the bitmap through its relocated address literal.
GUSED    DS    CL700
ETOATAB  DC    F'-1'
         DC    F'0',F'0',F'0',F'0',F'0',F'9',F'0',F'0'
         DC    F'0',F'0',F'0',F'11',F'12',F'13',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'10',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'10',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'32',F'0',F'91',F'93',F'0',F'0',F'0',F'0'
         DC    F'0',F'0',F'0',F'46',F'60',F'40',F'43',F'124'
         DC    F'38',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
* HERCULES DEFAULT INPUT USES X'5F' FOR '^'; HISTORICAL X'65' BELOW
* REMAINS AS A NON-CONFLICTING ALIAS FOR '^'.
         DC    F'0',F'0',F'33',F'36',F'42',F'41',F'59',F'94'
         DC    F'45',F'47',F'92',F'0',F'0',F'94',F'95',F'0'
* HERCULES DEFAULT INPUT USES X'6A' FOR '|'. HISTORICAL X'4F' ABOVE
* REMAINS AS A NON-CONFLICTING ALIAS.
         DC    F'0',F'0',F'124',F'44',F'37',F'96',F'62',F'63'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'0',F'0',F'58',F'35',F'64',F'39',F'61',F'34'
         DC    F'0',F'97',F'98',F'99',F'100',F'101',F'102',F'103'
         DC    F'104',F'105',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'0',F'106',F'107',F'108',F'109',F'110',F'111',F'112'
         DC    F'113',F'114',F'0',F'0',F'0',F'0',F'0',F'0'
* HERCULES DEFAULT INPUT USES X'A1' FOR '~'.
         DC    F'0',F'126',F'115',F'116',F'117',F'118',F'119',F'120'
* HERCULES DEFAULT INPUT USES X'AD' FOR '['.
         DC    F'121',F'122',F'0',F'0',F'0',F'91',F'0',F'0'
         DC    F'0',F'0',F'0',F'0',F'0',F'0',F'0',F'0'
* HERCULES DEFAULT INPUT USES X'BD' FOR ']'.
         DC    F'0',F'0',F'0',F'0',F'0',F'93',F'0',F'0'
* HERCULES DEFAULT INPUT USES X'C0' FOR '{'.
         DC    F'123',F'65',F'66',F'67',F'68',F'69',F'70',F'71'
         DC    F'72',F'73',F'0',F'0',F'0',F'0',F'0',F'0'
* HERCULES DEFAULT INPUT USES X'D0' FOR '}'.
         DC    F'125',F'74',F'75',F'76',F'77',F'78',F'79',F'80'
         DC    F'81',F'82',F'0',F'0',F'0',F'0',F'0',F'0'
* HERCULES DEFAULT INPUT USES X'E0' FOR '\'. HISTORICAL X'62' ABOVE
* REMAINS AS A NON-CONFLICTING ALIAS.
         DC    F'92',F'0',F'83',F'84',F'85',F'86',F'87',F'88'
         DC    F'89',F'90',F'0',F'0',F'0',F'0',F'0',F'0'
         DC    F'48',F'49',F'50',F'51',F'52',F'53',F'54',F'55'
         DC    F'56',F'57',F'0',F'0',F'0',F'0',F'0',F'0'
* R8 is the formatter base, R2 is the validated byte address.
         DS    0F
DATEFMT  DS    0H
         USING DATEFMT,R8
         ST    R14,DATERET
         ST    R2,DATEPTR
         TIME  DEC
         L     R2,DATEPTR
         MVC   0(12,R2),DATETPL
         LR    R3,R1
         SRL   R3,20
         N     R3,DTF15
         LR    R4,R1
         SRL   R4,16
         N     R4,DTF15
         LA    R5,48(R3)
         STC   R5,10(R2)
         LA    R5,48(R4)
         STC   R5,11(R2)
         MH    R3,DTH10
         AR    R3,R4
* Only year 00 needs the century digit for the 1900/2000 window.
         LTR   R3,R3
         BNZ   DTLEAP
         LR    R3,R1
         SRL   R3,24
         N     R3,DTF15
         X     R3,DTF1
DTLEAP   N     R3,DTF3
         B     DTDAY
DTDAY    LR    R4,R1
         SRL   R4,12
         N     R4,DTF15
         MH    R4,DTH100
         LR    R5,R1
         SRL   R5,8
         N     R5,DTF15
         MH    R5,DTH10
         AR    R4,R5
         SRL   R1,4
         N     R1,DTF15
         AR    R4,R1
         LA    R5,DTMONTH
         LA    R6,1
DTNEXT   SR    R7,R7
         IC    R7,0(R5)
         CH    R6,DTH2
         BNE   DTCMP
         LTR   R3,R3
         BNZ   DTCMP
         LA    R7,1(R7)
DTCMP    CR    R4,R7
         BNH   DTFOUND
         SR    R4,R7
         LA    R5,4(R5)
         LA    R6,1(R6)
         CH    R6,DTH12
         BNH   DTNEXT
         LA    R0,1
         B     DTRET
DTFOUND  MVC   6(3,R2),1(R5)
         LA    R5,32
DTTENS   CH    R4,DTH10
         BL    DTDIGIT
         SH    R4,DTH10
         LA    R5,1(R5)
         B     DTTENS
DTDIGIT  CH    R5,DTH32
         BE    DTUNITS
         LA    R5,16(R5)
         STC   R5,3(R2)
DTUNITS  LA    R4,48(R4)
         STC   R4,4(R2)
         SR    R0,R0
DTRET    L     R14,DATERET
         BR    R14
         DS    0F
DATERET  DS    F
DATEPTR  DS    F
DATETPL  DC    X'0B2020202020202020202020'
DTMONTH  DC    X'1F4A414E',X'1C464542',X'1F4D4152',X'1E415052'
         DC    X'1F4D4159',X'1E4A554E',X'1F4A554C',X'1F415547'
         DC    X'1E534550',X'1F4F4354',X'1E4E4F56',X'1F444543'
DTF15    DC    F'15'
DTH10    DC    H'10'
DTF1     DC    F'1'
DTF3     DC    F'3'
DTH100   DC    H'100'
DTH2     DC    H'2'
DTH12    DC    H'12'
DTH32    DC    H'32'
         DROP  R8
* Qualified name parser. R0: zero plain, one qualified, minus one bad.
         DS    0F
MNAME    DS    0H
         USING MNAME,R5
         L     R4,MQUAL
         MVI   0(R4),0
         SR    R1,R1
         IC    R1,0(R2)
         SR    R3,R3
MNSCAN   CR    R3,R1
         BNL   MNPLAIN
         IC    R0,1(R3,R2)
         CLM   R0,1,MNOPEN
         BE    MNQUAL
         LA    R3,1(R3)
         B     MNSCAN
MNPLAIN  SR    R0,R0
         BR    R14
MNQUAL   LTR   R3,R3
         BZ    MNBAD
         CH    R3,MN8
         BH    MNBAD
         IC    R0,0(R1,R2)
         CLM   R0,1,MNCLOSE
         BNE   MNBAD
         SR    R1,R3
         BCTR  R1,0
         BCTR  R1,0
         LTR   R1,R1
         BNP   MNBAD
         CH    R1,MN8
         BH    MNBAD
         L     R4,MDDBUF
         MVC   0(8,R4),MBLANK
* EX with register zero leaves the instruction byte unchanged.
         LR    R0,R1
         LR    R1,R3
         BCTR  R1,0
         EX    R1,MNDDCP
         LR    R1,R0
         LA    R2,2(R3,R2)
         LA    R4,MMEMBER
         MVC   0(8,R4),MBLANK
         LR    R3,R1
         BCTR  R3,0
         EX    R3,MNMCP
         SR    R3,R3
MNVALID  IC    R0,0(R3,R2)
         CLM   R0,1,MNSPACE
         BE    MNBAD
         CLM   R0,1,MNOPEN
         BE    MNBAD
         CLM   R0,1,MNCLOSE
         BE    MNBAD
         LA    R3,1(R3)
         CR    R3,R1
         BL    MNVALID
         L     R4,MQUAL
         MVI   0(R4),1
         LA    R0,1
         BR    R14
MNBAD    L     R0,MMINUS
         BR    R14
* EX ORs count minus one into the zero length field of a one-byte MVC.
MNDDCP   MVC   0(1,R4),1(R2)
MNMCP    MVC   0(1,R4),0(R2)
         DS    0F
MQUAL    DC    A(MEMQUAL)
MDDBUF   DC    A(NAMEBUF)
MMINUS   DC    F'-1'
MN8      DC    H'8'
MNOPEN   DC    C'('
MNCLOSE  DC    C')'
MNSPACE  DC    C' '
         DS    0F
MBLANK   DC    CL8' '
MLIST    DC    H'1',H'12'
MMEMBER  DS    CL8
MTTR     DS    CL4
         DROP  R5
* Position the new DCB. BLDL and FIND share the serialized list.
MPOSIT   DS    0H
         USING MPOSIT,R5
         ST    R14,MPRET
         ST    R2,MPDCB
         L     R3,MPLIST
         BLDL  (2),(3)
         LTR   R15,R15
         BNZ   MPDONE
         L     R2,MPDCB
         L     R3,MPTTR
         FIND  (2),(3),C
MPDONE   L     R14,MPRET
         BR    R14
         DS    0F
MPRET    DS    F
MPDCB    DS    F
MPLIST   DC    A(MLIST)
MPTTR    DC    A(MTTR)
         DROP  R5
* At most one synchronous READ/CHECK is outstanding in the interpreter.
MREAD    DS    0H
         USING MREAD,R5
         ST    R14,MRRET
         READ  MRDECB,SF,(2),(3),80
         CHECK MRDECB
         SR    R0,R0
         B     MRDONE
MREOF    BALR  R5,0
MRLOCAL  DS    0H
         USING MRLOCAL,R5
         LA    R0,1
         L     R14,MRRET
         BR    R14
         DROP  R5
         USING MREAD,R5
MRDONE   L     R14,MRRET
         BR    R14
         DS    0F
MRRET    DS    F
MEMDCBT  DCB   DDNAME=DYNI,DSORG=PO,MACRF=R,EODAD=MREOF,EXLST=GENEXL
MEMDCBL  EQU   *-MEMDCBT
         LTORG
         DROP  R5
* CBR.6 floating-point helper X46. R8 is the extension base.
* A = selector, B = first operand, M[P+4] = second operand.
*  1 FLOAT  integer B to short hexadecimal floating point
*  2 ADD    B + operand 2
*  3 MUL    B * operand 2
*  4 DIV    B / operand 2
*  5 STATUS return and clear the sticky status word
* Operands to ADD, MUL and DIV must be normalized or zero. Every
* operation runs on the hardware at exponents near X'40', so no
* program interrupt is possible. The result exponent is then range
* checked. STATUS bits: 1 overflow, 2 divide by zero, 4 invalid
* operand or selector, 8 underflow flushed to true zero.
FLTREC   DS    0H
         USING FLTREC,R8
         L     R2,P
         C     R2,STKBASE
         BL    FLTBADP
         L     R3,PROGWORD
         A     R3,=A(PROGCNT-4)
         CR    R2,R3
         BNL   FLTBADP
         SLL   R2,2
         L     R5,16(R2)
         L     R4,B
         L     R2,A
         C     R2,=F'1'
         BE    FLTFLT
         C     R2,=F'2'
         BE    FLTBIN
         C     R2,=F'3'
         BE    FLTBIN
         C     R2,=F'4'
         BE    FLTBIN
         C     R2,=F'5'
         BE    FLTSTS
         OI    FLTST+3,X'04'
FLTZERO  SR    R0,R0
FLTRES   ST    R0,A
         B     FETCH
FLTBADP  L     R2,=A(RBYADR)
         B     INTFAULT
* FLOAT: the CG370 CGFLOAT sequence, truncated to a short result.
FLTFLT   LR    R2,R4
         LPR   R3,R2
         N     R2,=X'80000000'
         STM   R2,R3,FLTWS
         OI    FLTWS,X'4E'
         SDR   0,0
         AD    0,FLTWS
         STE   0,FLTWS
         L     R0,FLTWS
         B     FLTRES
FLTSTS   L     R0,FLTST
         SR    R2,R2
         ST    R2,FLTST
         B     FLTRES
* Binary operations. R2 = selector, R4 = x, R5 = y.
FLTBIN   ST    R2,FLTSEL
         L     R6,=X'00FFFFFF'
         NR    R6,R4
         BZ    FLTXZ
         LR    R3,R4
         N     R3,=X'00F00000'
         BZ    FLTINV
         L     R7,=X'00FFFFFF'
         NR    R7,R5
         BZ    FLTYZ
         LR    R3,R5
         N     R3,=X'00F00000'
         BZ    FLTINV
* Both operands nonzero and normalized. R2 = ex, R3 = ey.
         LR    R2,R4
         SRL   R2,24
         N     R2,=F'127'
         LR    R3,R5
         SRL   R3,24
         N     R3,=F'127'
         L     R6,FLTSEL
         C     R6,=F'3'
         BE    FLTMUL
         BH    FLTDIV
* ADD: a gap of more than seven digits leaves the larger operand.
         LR    R6,R2
         SR    R6,R3
         C     R6,=F'7'
         BH    FLTRX
         C     R6,=F'-7'
         BL    FLTRY
         LR    R7,R2
         CR    R7,R3
         BNL   FLTMAX
         LR    R7,R3
FLTMAX   SH    R7,=H'64'
         SR    R2,R7
         SR    R3,R7
         SLL   R2,24
         SLL   R3,24
         N     R4,=X'80FFFFFF'
         OR    R4,R2
         N     R5,=X'80FFFFFF'
         OR    R5,R3
         LR    R6,R7
         ST    R4,FLTWS
         ST    R5,FLTWS+4
         LE    0,FLTWS
         AE    0,FLTWS+4
         STE   0,FLTWS
         L     R4,FLTWS
         L     R7,=X'00FFFFFF'
         NR    R7,R4
         BZ    FLTZERO
         B     FLTFIN
FLTRX    LR    R0,R4
         B     FLTRES
FLTRY    LR    R0,R5
         B     FLTRES
* MUL: both exponents move to X'40'; k = ex + ey - 128.
FLTMUL   LR    R6,R2
         AR    R6,R3
         SH    R6,=H'128'
         BAL   R14,FLTPREP
         LE    0,FLTWS
         ME    0,FLTWS+4
         STE   0,FLTWS
         L     R4,FLTWS
         B     FLTFIN
* DIV: both exponents move to X'40'; k = ex - ey.
FLTDIV   LR    R6,R2
         SR    R6,R3
         BAL   R14,FLTPREP
         LE    0,FLTWS
         DE    0,FLTWS+4
         STE   0,FLTWS
         L     R4,FLTWS
         B     FLTFIN
* Put both operands into FLTWS with their exponent fields set to X'40'.
FLTPREP  N     R4,=X'80FFFFFF'
         O     R4,=X'40000000'
         N     R5,=X'80FFFFFF'
         O     R5,=X'40000000'
         ST    R4,FLTWS
         ST    R5,FLTWS+4
         BR    R14
* Add k to the result exponent and range check it.
FLTFIN   LR    R2,R4
         SRL   R2,24
         N     R2,=F'127'
         AR    R2,R6
         LTR   R2,R2
         BM    FLTUND
         C     R2,=F'127'
         BH    FLTOVF
         SLL   R2,24
         N     R4,=X'80FFFFFF'
         OR    R4,R2
         LR    R0,R4
         B     FLTRES
FLTUND   OI    FLTST+3,X'08'
         B     FLTZERO
FLTOVF   OI    FLTST+3,X'01'
         N     R4,=X'80000000'
         O     R4,=X'7FFFFFFF'
         LR    R0,R4
         B     FLTRES
FLTINV   OI    FLTST+3,X'04'
         B     FLTZERO
* x is zero. ADD returns y, MUL returns zero, DIV needs y nonzero.
FLTXZ    L     R6,FLTSEL
         L     R7,=X'00FFFFFF'
         NR    R7,R5
         C     R6,=F'4'
         BE    FLTXZD
         C     R6,=F'3'
         BE    FLTZERO
         LTR   R7,R7
         BZ    FLTZERO
         LR    R3,R5
         N     R3,=X'00F00000'
         BZ    FLTINV
         LR    R0,R5
         B     FLTRES
FLTXZD   LTR   R7,R7
         BNZ   FLTZERO
FLTDZ    OI    FLTST+3,X'02'
         B     FLTZERO
* y is zero and x is nonzero. ADD returns x, MUL zero, DIV is an error.
FLTYZ    L     R6,FLTSEL
         C     R6,=F'4'
         BE    FLTDZ
         C     R6,=F'3'
         BE    FLTZERO
         LR    R0,R4
         B     FLTRES
         LTORG
         DS    0D
FLTWS    DS    D
FLTST    DC    F'0'
FLTSEL   DC    F'0'
         DROP  R8
         END   ICINT20
