* Private pre-COMPILE snapshot. R1=primary, R8=DEBUGINT, R12=G.
* R4=selected START, R5=root, R7=PARMS, R9=safe limit.
* No branch to the selected START. Return to BCPLMAIN cleanup.
NC1SNAP  CSECT
         USING NC1SNAP,15
         STM   0,14,SAVED
         LR    10,15
         DROP  15
         USING NC1SNAP,10
         ST    1,INFO
         ST    8,INFO+4
         ST    12,INFO+8
         ST    4,INFO+12
         ST    5,INFO+16
         ST    7,INFO+20
         ST    9,INFO+24
         L     3,248(9)
         ST    3,INFO+28
         L     3,252(9)
         ST    3,INFO+32
         L     3,=A(BCPLMAIN)
         ST    3,INFO+36
         OPEN  (OUT,(OUTPUT))
         TM    OUT+48,X'10'
         BNO   FAILED
         LA    8,INFO
         L     9,=F'-1'
         BAL   11,WRITE
         L     8,INFO+8
         SR    9,9
MORE     BAL   11,WRITE
         LA    8,40(8)
         LA    9,10(9)
         C     9,=F'700'
         BL    MORE
         CLOSE (OUT)
         SR    15,15
         B     RETURN
FAILED   LA    15,12
RETURN   LM    0,14,SAVED
         BR    14
* Binary index and ten fullwords as EBCDIC hex.
WRITE    ST    9,BLOCK
         MVC   BLOCK+4(40),0(8)
         LA    5,BLOCK
         LA    6,HEXOUT
         LA    7,44
         LA    2,DIGITS
BYTE     SR    3,3
         IC    3,0(5)
         LR    4,3
         SRL   4,4
         IC    4,0(4,2)
         STC   4,0(6)
         N     3,=F'15'
         IC    3,0(3,2)
         STC   3,1(6)
         LA    5,1(5)
         LA    6,2(6)
         BCT   7,BYTE
         PUT   OUT,LINE
         BR    11
         EXTRN BCPLMAIN
         LTORG
SAVED    DS    15F
INFO     DS    10F
BLOCK    DS    11F
OUT      DCB   DDNAME=BINDOUT,DSORG=PS,MACRF=PM
DIGITS   DC    C'0123456789ABCDEF'
LINE     DC    C'NC1BIND '
HEXOUT   DS    CL88
         DC    CL36' '
         END   NC1SNAP
