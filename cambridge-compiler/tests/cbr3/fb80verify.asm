FB80VER  CSECT
         STM   14,12,12(13)
         LR    12,15
         USING FB80VER,12
         LA    3,SAVE
         ST    13,4(3)
         ST    3,8(13)
         LR    13,3
         OPEN  (OUTCARDS,(INPUT))
         OPEN  (EXPECT,(INPUT))
         OPEN  (SYSPRINT,(OUTPUT))
         LA    6,1
LOOP     GET   OUTCARDS,ACTUAL
         GET   EXPECT,WANTED
         CLC   ACTUAL(80),WANTED
         BNE   DIFF
         LA    6,1(6)
         CH    6,=H'4'
         BL    LOOP
         GET   OUTCARDS,ACTUAL
         B     EXTRA
OUTEOF   CH    6,=H'4'
         BNE   SHORT
         GET   EXPECT,WANTED
         B     SHORT
EXPEOF   CH    6,=H'4'
         BNE   EXTRA
         PUT   SYSPRINT,OK
         SR    7,7
         B     FINISH
DIFF     LA    3,ACTUAL
         LA    4,WANTED
         LA    5,1
BYTE     CLC   0(1,3),0(4)
         BNE   DIAG
         LA    3,1(3)
         LA    4,1(4)
         LA    5,1(5)
         B     BYTE
DIAG     CVD   6,DECIMAL
         UNPK  RECNO,DECIMAL
         OI    RECNO+1,X'F0'
         CVD   5,DECIMAL
         UNPK  COLUMN,DECIMAL
         OI    COLUMN+1,X'F0'
         PUT   SYSPRINT,MISMATCH
         B     BAD
SHORT    PUT   SYSPRINT,EARLYEOF
         B     BAD
EXTRA    PUT   SYSPRINT,LATEEOF
BAD      LA    7,12
FINISH   CLOSE (OUTCARDS)
         CLOSE (EXPECT)
         CLOSE (SYSPRINT)
         L     13,4(13)
         ST    7,16(13)
         LM    14,12,12(13)
         BR    14
         DS    0D
SAVE     DS    18F
DECIMAL  DS    D
OUTCARDS DCB   DDNAME=SYSGO,DSORG=PS,MACRF=GM,EODAD=OUTEOF
EXPECT   DCB   DDNAME=EXPECT,DSORG=PS,MACRF=GM,EODAD=EXPEOF
SYSPRINT DCB   DDNAME=SYSPRINT,DSORG=PS,MACRF=PM
ACTUAL   DS    CL80
WANTED   DS    CL80
OK       DC    CL132'CBR3 PASS ALL THREE FB80 RECORDS AND EOF'
EARLYEOF DC    CL132'CBR3 FAIL EARLY EOF ON SYSGO'
LATEEOF  DC    CL132'CBR3 FAIL RECORD COUNT AT EXPECT OR SYSGO'
MISMATCH DC    C'CBR3 FAIL RECORD '
RECNO    DC    CL2'  '
         DC    C' BYTE '
COLUMN   DC    CL2'  '
         DC    CL105' '
         END   FB80VER
