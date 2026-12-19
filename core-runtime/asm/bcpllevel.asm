***********************************************************************
* BCPLLEVL and BCPLLJMP: historical G31 LEVEL and G32 LONGJUMP.
* DOCMEMO: LEVEL returns P for a nonlocal jump to an outer
* activation. BLIB BACKTRACE shifts LEVEL() right twice, confirming
* P is a machine byte pointer, not a BCPL word pointer.
***********************************************************************
BCPLLEV  CSECT
         ENTRY BCPLLEVL,BCPLLJMP
         EXTRN STKLIM
*
* Leaf call has not entered a new frame; R5 is the caller's P.
BCPLLEVL LR    7,5
         L     4,0(5)
         BR    6
*
* R7 = target activation P (byte address), R8 = label address.
* Follow the active saved-P chain. Never restore a foreign or
* inactive activation; G54 and STKLIM describe the active stack.
BCPLLJMP DS    0H
         USING BCPLLJMP,4
         L     9,216(12)
         SLL   9,2
         CLR   7,9
         BL    LJFAIL
         CLR   7,5
         BH    LJFAIL
         LR    9,7
         N     9,=F'3'
         BNZ   LJFAIL
         LTR   8,8
         BZ    LJFAIL
         CL    8,=X'00FFFFFF'
         BH    LJFAIL
         LR    9,8
         N     9,=F'1'
         BNZ   LJFAIL
         L     9,=A(STKLIM)
         L     9,0(9)
         AH    9,=H'-12'
         CLR   5,9
         BH    LJFAIL
         LR    9,5
LJSCAN   CLR   9,7
         BE    LJGO
         L     14,4(9)
         CLR   14,9
         BNL   LJFAIL
         CLR   14,7
         BL    LJFAIL
         LR    10,14
         N     10,=F'3'
         BNZ   LJFAIL
         LR    9,14
         B     LJSCAN
*
* C.LAB discards volatile registers. CGAPPLY recomputes W from P.
* Restore target procedure base from frame word zero and branch.
LJGO     LR    5,7
         LR    15,5
         L     4,0(5)
         BR    8
LJFAIL   LA    7,12
         L     4,120(12)
         BR    4
         LTORG
         DROP  4
         END   BCPLLEV
