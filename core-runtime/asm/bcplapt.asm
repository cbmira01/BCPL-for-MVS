***********************************************************************
* BCPL FOR MVS 3.8 RECONSTRUCTION - BCPLAPT
*
* Core Runtime argument-vector and workspace support.
* APTOVEC calls a procedure with a workspace vector.
*
* LINKAGE:
* APLIMIT is exported here and initialized by BCPLMAIN.
* Stack/workspace bounds errors transfer to STKOVFL.
***********************************************************************

BCPLAPT  CSECT
         ENTRY APTOVEC,APLIMIT
         EXTRN STKOVFL
* APTOVEC: R7=procedure entry, R8=upper bound.
* Build a word-addressed argument vector above the caller frame.
* Invoke the procedure through normal BCPL linkage; the caller
* must have enough checked workspace for its argument words.
* R4 IS THE BCPL ENTRY ADDRESS. KEEP THE CALLER FRAME UNTOUCHED
* UNTIL THE ACTIVE STACK CAN HOLD 20 BYTES PLUS 4*N PLUS 16.
APTOVEC  DS    0H
         USING APTOVEC,4
         L     14,APLIMIT
         CLR   14,15
         BL    APERROR
         SLR   14,15
         CL    14,=F'36'
         BL    APERROR
         SL    14,=F'36'
         SRL   14,2
* UNSIGNED COMPARE REJECTS NEGATIVE COUNTS AS WELL AS LARGE COUNTS.
         CLR   8,14
         BH    APERROR
         STM   4,6,0(15)
         ST    10,12(15)
         LR    5,15
         LR    14,8
         SLL   14,2
         LA    14,20(14)
         LR    4,15
         AR    4,14
         LR    14,7
         LA    7,16(15)
         SRL   7,2
         LR    15,4
         LR    4,14
         L     10,12(5)
         BALR  6,4
         L     6,8(5)
         L     5,4(5)
         L     4,0(5)
         BCR   15,6
* Invalid counts and exhausted workspace take the same
* nonreturning overflow path as a checked BCPL procedure entry.
APERROR  L     4,=A(STKOVFL)
         BR    4
         LTORG
APLIMIT  DC    F'0'
         DROP  4
         END   BCPLAPT
