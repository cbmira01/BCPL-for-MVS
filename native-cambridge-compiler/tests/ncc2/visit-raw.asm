* Observe inline words independently of BLIB after normal return.
NC2READ  CSECT
         EXTRN NC2VISIT
         STM   14,12,12(13)
         LR    12,15
         USING NC2READ,12
         ST    13,SAVE+4
         LA    3,SAVE
         ST    3,8(13)
         LR    13,3
         L     15,=A(NC2VISIT)
         BALR  14,15
         LTR   15,15
         BNZ   RETURN
         OPEN  (RAWOUT,(OUTPUT))
         L     3,=A(NC2VISIT)
         LA    4,OFFSETS
         LA    5,30
         LA    8,DIGITS
NEXT     LH    6,0(4)
         AR    6,3
         LA    7,VALUE
         LA    10,4
BYTE     SR    9,9
         IC    9,0(6)
         LR    11,9
         SRL   11,4
         IC    11,0(11,8)
         STC   11,0(7)
         N     9,=F'15'
         IC    9,0(9,8)
         STC   9,1(7)
         LA    6,1(6)
         LA    7,2(7)
         BCT   10,BYTE
         PUT   RAWOUT,LINE
         LA    4,2(4)
         BCT   5,NEXT
         CLOSE (RAWOUT)
         SR    15,15
RETURN   L     13,SAVE+4
         LM    14,14,12(13)
         LM    0,12,20(13)
         BR    14
SAVE     DS    18F
RAWOUT   DCB   DDNAME=RAWOUT,DSORG=PS,MACRF=PM
DIGITS   DC    C'0123456789ABCDEF'
LINE     DC    C'NC2RAW '
VALUE    DS    CL8
         DC    CL65' '
OFFSETS  DS    0H
@OFFSETS@
         LTORG
         END
