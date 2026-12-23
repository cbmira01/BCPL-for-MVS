* Materialize one retained FB80 object selected by a single letter.
NC2COPY  CSECT
         STM   14,12,12(13)
         LR    12,15
         USING NC2COPY,12
         ST    13,SAVE+4
         LA    3,SAVE
         ST    3,8(13)
         LR    13,3
         L     2,0(1)
         CLC   0(2,2),=H'1'
         BNE   BAD
@SELECT@
BAD      LA    15,16
         B     RETURN
WRITE    OPEN  (CARDS,(OUTPUT))
NEXT     MVC   RECORD(80),0(5)
         PUT   CARDS,RECORD
         LA    5,80(5)
         BCT   6,NEXT
         CLOSE (CARDS)
         SR    15,15
RETURN   L     13,SAVE+4
         LM    14,14,12(13)
         LM    0,12,20(13)
         BR    14
SAVE     DS    18F
RECORD   DS    CL80
CARDS    DCB   DDNAME=CARDS,DSORG=PS,MACRF=PM
         LTORG
@CARDS@
         END
