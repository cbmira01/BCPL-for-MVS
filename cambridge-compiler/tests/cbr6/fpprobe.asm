CBR6FP   CSECT
* CBR.6 round A1: System/370 floating-point oracle probe.
* Runs the CG370 FLOAT and FIX instruction sequences (cg 1694-1722)
* and short AE/SE/ME/DE/CE/LCER/LPER operations on a table of operands.
* Each result is printed as hex. The host model checks every line.
* The table markers below are replaced by tools/checks/run-cbr6-probe.
         STM   14,12,12(13)
         LR    12,15
         USING CBR6FP,12
         LA    3,SAVE
         ST    13,4(3)
         ST    3,8(13)
         LR    13,3
         OPEN  (SYSPRINT,(OUTPUT))
*
* FLOAT: the CGFLOAT sequence.
         LA    4,INTS
         LA    5,NINTS
FLLOOP   L     2,0(4)
         ST    2,AVAL
         LPR   3,2
         N     2,=X'80000000'
         STM   2,3,WS
         OI    WS,X'4E'
         SDR   0,0
         AD    0,WS
         STE   0,R1VAL
         STD   0,LONGW
         MVC   R2VAL,LONGW+4
         MVC   LOP,=C'FLT'
         MVI   HB,C'Y'
         BAL   11,EMIT
         LA    4,4(4)
         BCT   5,FLLOOP
*
* FIX: the CGFIX sequence.
         LA    4,FIXV
         LA    5,NFIXV
FXLOOP   MVC   AVAL,0(4)
         LE    2,AVAL
         SDR   0,0
         LER   0,2
         AD    0,FIXC
         STD   0,WS
         MVC   R1VAL,WS+4
         MVC   R2VAL,WS
         MVC   LOP,=C'FIX'
         MVI   HB,C'Y'
         BAL   11,EMIT
         LA    4,4(4)
         BCT   5,FXLOOP
*
* Binary operations over all operand pairs.
         LA    4,VALS
         LA    5,NVALS
OUTER    LA    6,VALS
         LA    7,NVALS
INNER    MVC   AVAL,0(4)
         MVC   BVAL,0(6)
         LE    0,AVAL
         AE    0,BVAL
         STE   0,R1VAL
         MVC   LOP,=C'ADD'
         MVI   H2,C'Y'
         BAL   11,EMIT
         LE    0,AVAL
         SE    0,BVAL
         STE   0,R1VAL
         MVC   LOP,=C'SUB'
         MVI   H2,C'Y'
         BAL   11,EMIT
         LE    0,AVAL
         ME    0,BVAL
         STE   0,R1VAL
         MVC   LOP,=C'MUL'
         MVI   H2,C'Y'
         BAL   11,EMIT
         CLC   BVAL,=F'0'
         BE    NODIV
         LE    0,AVAL
         DE    0,BVAL
         STE   0,R1VAL
         MVC   LOP,=C'DIV'
         MVI   H2,C'Y'
         BAL   11,EMIT
NODIV    LE    0,AVAL
         CE    0,BVAL
         BE    CEQ
         BL    CLO
         MVC   R1VAL,=F'2'
         B     CDONE
CEQ      MVC   R1VAL,=F'0'
         B     CDONE
CLO      MVC   R1VAL,=F'1'
CDONE    MVC   LOP,=C'CMP'
         MVI   H2,C'Y'
         BAL   11,EMIT
         LA    6,4(6)
         BCT   7,INNER
         LA    4,4(4)
         BCT   5,OUTER
*
* Unary operations.
         LA    4,VALS
         LA    5,NVALS
UNLOOP   MVC   AVAL,0(4)
         LE    0,AVAL
         LCER  0,0
         STE   0,R1VAL
         MVC   LOP,=C'NEG'
         MVI   HB,C'Y'
         MVI   H2,C'Y'
         BAL   11,EMIT
         LE    0,AVAL
         LPER  0,0
         STE   0,R1VAL
         MVC   LOP,=C'ABS'
         MVI   HB,C'Y'
         MVI   H2,C'Y'
         BAL   11,EMIT
         LA    4,4(4)
         BCT   5,UNLOOP
*
         CLOSE (SYSPRINT)
         L     13,4(13)
         LM    14,12,12(13)
         SR    15,15
         BR    14
*
* Convert AVAL, BVAL, R1VAL and R2VAL, blank hidden fields, print.
EMIT     LA    9,AVAL
         LA    8,LFA
         BAL   10,HEX8
         LA    9,BVAL
         LA    8,LFB
         BAL   10,HEX8
         LA    9,R1VAL
         LA    8,LFR1
         BAL   10,HEX8
         LA    9,R2VAL
         LA    8,LFR2
         BAL   10,HEX8
         CLI   HB,C'Y'
         BNE   EMIT1
         MVC   LFB,DASHES
         MVI   HB,C'N'
EMIT1    CLI   H2,C'Y'
         BNE   EMIT2
         MVC   LFR2,DASHES
         MVI   H2,C'N'
EMIT2    PUT   SYSPRINT,LINE
         BR    11
HEX8     MVC   TMP(4),0(9)
         MVI   TMP+4,0
         UNPK  UNP(9),TMP(5)
         TR    UNP(8),HEXT-240
         MVC   0(8,8),UNP
         BR    10
         LTORG
         DS    0D
SAVE     DS    18F
WS       DS    D
LONGW    DS    D
FIXC     DC    X'4F08000000000000'
SYSPRINT DCB   DDNAME=SYSPRINT,DSORG=PS,MACRF=PM
AVAL     DC    F'0'
BVAL     DC    F'0'
R1VAL    DC    F'0'
R2VAL    DC    F'0'
HB       DC    C'N'
H2       DC    C'N'
TMP      DS    CL5
UNP      DS    CL9
HEXT     DC    C'0123456789ABCDEF'
DASHES   DC    C'--------'
LINE     DC    C'CBR6 '
LOP      DC    CL3' '
         DC    C' '
LFA      DS    CL8
         DC    C' '
LFB      DS    CL8
         DC    C' '
LFR1     DS    CL8
         DC    C' '
LFR2     DS    CL8
         DC    CL88' '
         DS    0F
VALS     DS    0F
@VALS@
NVALS    EQU   (*-VALS)/4
INTS     DS    0F
@INTS@
NINTS    EQU   (*-INTS)/4
FIXV     DS    0F
@FIXV@
NFIXV    EQU   (*-FIXV)/4
         END   CBR6FP
