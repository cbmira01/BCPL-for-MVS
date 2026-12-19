* Native Cambridge Compiler static section address table.
* BCPL is the primary entry; BLIB is imported separately.
BCPLSTB  CSECT
         ENTRY BSECBEG,BSECEND
         EXTRN SYN,LEX,TRNA,TRNB,CGA,CGB,CGC,CGD,CGE
BSECBEG  DS    0F
         DC    A(SYN,LEX,TRNA,TRNB)
         DC    A(CGA,CGB,CGC,CGD,CGE)
BSECEND  EQU   *
         END   BCPLSTB
