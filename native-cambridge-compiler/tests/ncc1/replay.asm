* NCC.1 private FB80 writer and independent QSAM readback.
* PARM=W writes OUTOBJ. PARM=V compares INOBJ to all saved cards.
NCCLOAD  CSECT
         STM   14,12,12(13)
         LR    12,15
         USING NCCLOAD,12
         LA    3,SAVE
         ST    13,4(3)
         ST    3,8(13)
         LR    13,3
         L     2,0(1)
         LA    6,CARDS
         L     7,=A(LAST)
         CLC   0(2,2),=H'1'
         BNE   BAD
         CLI   2(2),C'V'
         BE    VERIFY
         CLI   2(2),C'W'
         BNE   BAD
         OPEN  (OUTOBJ,(OUTPUT))
WRITE    PUT   OUTOBJ,(6)
         LA    6,80(6)
         CLR   6,7
         BL    WRITE
         CLOSE (OUTOBJ)
         B     GOOD
VERIFY   OPEN  (INOBJ,(INPUT))
READ     GET   INOBJ,BUFFER
         CLR   6,7
         BNL   DIFF
         CLC   BUFFER(80),0(6)
         BNE   DIFF
         LA    6,80(6)
         B     READ
EOFREAD  CLR   6,7
         BNE   DIFF
         CLOSE (INOBJ)
GOOD     SR    15,15
         B     RETURN
DIFF     CLOSE (INOBJ)
BAD      LA    15,12
RETURN   L     13,4(13)
         L     14,12(13)
         LM    0,12,20(13)
         BR    14
         LTORG
SAVE     DS    18F
INOBJ    DCB   DDNAME=INOBJ,DSORG=PS,MACRF=GM,EODAD=EOFREAD
OUTOBJ   DCB   DDNAME=OUTOBJ,DSORG=PS,MACRF=PM
BUFFER   DS    CL80
CARDS    DS    0F
