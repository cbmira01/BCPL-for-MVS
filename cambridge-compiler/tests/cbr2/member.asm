MEMCHECK CSECT
         STM   14,12,12(13)
         LR    12,15
         USING MEMCHECK,12
         LA    3,SAVE
         ST    13,4(3)
         ST    3,8(13)
         LR    13,3
         OPEN  (LIB,(INPUT))
         LA    8,4
         TM    LIB+48,X'10'
         BNO   RETURN
         BLDL  LIB,LIST
         LA    8,8
         LTR   15,15
         BNZ   DONE
         FIND  LIB,TTR,C
         LA    8,12
         LTR   15,15
         BNZ   DONE
         LA    8,20
         READ  MEMREAD,SF,LIB,RECORD,80
         CHECK MEMREAD
         CLC   RECORD(80),=CL80'AB'
         BNE   DONE
* Keep FIRST open while a separate DCB reads SECOND on the same DD.
         OPEN  (LIB2,(INPUT))
         LA    8,24
         TM    LIB2+48,X'10'
         BNO   DONE
         MVC   MEMBER,=CL8'SECOND'
         BLDL  LIB2,LIST
         LA    8,28
         LTR   15,15
         BNZ   DONE2
         FIND  LIB2,TTR,C
         LA    8,32
         LTR   15,15
         BNZ   DONE2
         LA    8,36
         READ  READ2,SF,LIB2,RECORD,80
         CHECK READ2
         CLC   RECORD(80),=CL80'XY'
         BNE   DONE2
         LA    8,40
         READ  RESUME,SF,LIB,RECORD,80
         CHECK RESUME
         CLC   RECORD(80),=CL80'CD'
         BNE   DONE2
         MVC   MEMBER,=CL8'ZZCBR2ZZ'
         BLDL  LIB,LIST
         LA    8,16
         CH    15,=H'4'
         BNE   DONE2
         SR    8,8
DONE2    CLOSE (LIB2)
DONE     CLOSE (LIB)
RETURN   LR    15,8
         L     13,4(13)
         L     14,12(13)
         LM    0,12,20(13)
         BR    14
LIBEND   CH    8,=H'40'
         BE    DONE2
         B     DONE
LIB      DCB   DDNAME=MEMLIB,DSORG=PO,MACRF=R,EODAD=LIBEND
LIB2     DCB   DDNAME=MEMLIB,DSORG=PO,MACRF=R,EODAD=DONE2
SAVE     DS    18F
LIST     DC    H'1',H'12'
MEMBER   DC    CL8'FIRST'
TTR      DS    CL3
         DS    X
RECORD   DS    CL80
         END   MEMCHECK
