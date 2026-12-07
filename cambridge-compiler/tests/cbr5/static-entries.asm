CBR5BRG  CSECT
         ENTRY CBR5GO1,CBR5GO2
         EXTRN CBR5APP,CBR5TWO
CBR5GO1  DS    0H
         USING CBR5GO1,15
         L     15,TARGET1
         BR    15
         DROP  15
CBR5GO2  DS    0H
         USING CBR5GO2,15
         L     15,TARGET2
         BR    15
         DROP  15
         DS    0F
TARGET1  DC    V(CBR5APP)
TARGET2  DC    V(CBR5TWO)
         END
