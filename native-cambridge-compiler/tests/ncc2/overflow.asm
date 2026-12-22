* Private MVS caller. R1 retains the original EXEC parameter list.
NC2WATCH CSECT
         EXTRN NC2LIMIT,IOSEL
         STM   14,12,12(13)
         LR    12,15
         USING NC2WATCH,12
         ST    13,SAVE+4
         LA    2,SAVE
         ST    2,8(13)
         LR    13,2
* Check the first procedure tag and prologue before any store.
         L     15,=A(NC2LIMIT)
         CLC   44(8,15),TAG
         BNE   BAD
         CLC   52(4,15),=X'9046F000'
         BNE   BAD
         CLC   56(4,15),=X'@SERVICE@'
         BNE   BAD
@BEFORE@
* Only the job-private in-storage copy receives the oversized frame.
         MVC   @FRAME@(4,15),=X'40000000'
         BALR  14,15
         LTR   15,15
         BNZ   BAD
         LA    2,SAVE
         CLR   13,2
         BNE   BAD
         L     3,=A(NC2LIMIT)
         CLC   @FRAME@(4,3),=X'40000000'
         BNE   BAD
@AFTER@
* Primary selection is rejected only after IOFIN deactivates it.
         LA    1,1
         L     15,=A(IOSEL)
         BALR  14,15
         C     15,=F'8'
         BNE   BAD
         SR    15,15
         B     DONE
BAD      LA    15,16
DONE     L     13,SAVE+4
         LM    14,14,12(13)
         LM    0,12,20(13)
         BR    14
TAG      DC    X'07',CL7'REFUSED'
SAVE     DS    18F
         LTORG
         END
