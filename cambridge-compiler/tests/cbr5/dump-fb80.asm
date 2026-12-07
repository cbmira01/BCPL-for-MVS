CBR5HEX  CSECT
         STM   14,12,12(13)
         LR    12,15
         USING CBR5HEX,12
         LA    3,SAVE
         ST    13,4(3)
         ST    3,8(13)
         LR    13,3
         L     2,0(1)
         MVC   ARM(1),2(2)
         OPEN  (CARDS,(INPUT))
         OPEN  (SYSPRINT,(OUTPUT))
NEXT     GET   CARDS,RECORD
         LA    5,RECORD
         MVI   HALF,C'1'
         BAL   10,PRINT
         MVI   HALF,C'2'
         BAL   10,PRINT
         B     NEXT
PRINT    LA    6,HEXOUT
         LA    7,40
         LA    8,DIGITS
BYTE     SR    9,9
         IC    9,0(5)
         LR    4,9
         SRL   4,4
         IC    4,0(4,8)
         STC   4,0(6)
         N     9,=F'15'
         IC    9,0(9,8)
         STC   9,1(6)
         LA    5,1(5)
         LA    6,2(6)
         BCT   7,BYTE
         PUT   SYSPRINT,LINE
         BR    10
DONE     CLOSE (CARDS)
         CLOSE (SYSPRINT)
         L     13,4(13)
         LM    14,12,12(13)
         SR    15,15
         BR    14
         LTORG
         DS    0F
SAVE     DS    18F
CARDS    DCB   DDNAME=CARDS,DSORG=PS,MACRF=GM,EODAD=DONE
SYSPRINT DCB   DDNAME=SYSPRINT,DSORG=PS,MACRF=PM
RECORD   DS    CL80
DIGITS   DC    C'0123456789ABCDEF'
LINE     DC    C'CBR5 '
ARM      DC    C' '
         DC    C' '
HALF     DC    C' '
         DC    C' '
HEXOUT   DS    CL80
         DC    CL43' '
         END   CBR5HEX
