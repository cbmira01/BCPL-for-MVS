DATEWORD CSECT
         STM   14,12,12(13)
         LR    12,15
         USING DATEWORD,12
         LA    3,SAVE
         ST    13,4(3)
         ST    3,8(13)
         LR    13,3
         OPEN  (PRINT,(OUTPUT))
         TIME  DEC
         LR    4,1
         LA    5,HEXOUT
         LA    6,8
NIBBLE   LR    7,4
         SRL   7,28
         IC    7,DIGITS(7)
         STC   7,0(5)
         SLL   4,4
         LA    5,1(5)
         BCT   6,NIBBLE
         PUT   PRINT,LINE
         CLOSE (PRINT)
         L     13,4(13)
         LM    14,12,12(13)
         SR    15,15
         BR    14
PRINT    DCB   DDNAME=SYSPRINT,DSORG=PS,MACRF=PM
SAVE     DS    18F
DIGITS   DC    C'0123456789ABCDEF'
LINE     DC    C'CBR2 TIME DEC R1='
HEXOUT   DS    CL8
         DC    CL107' '
         END   DATEWORD
