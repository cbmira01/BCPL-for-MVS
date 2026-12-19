* Empty application-specific static section address table.
* The byte after BSECEND ensures a nonempty relocatable CSECT.
BCPLSTB  CSECT
         ENTRY BSECBEG,BSECEND
BSECBEG  DS    0F
BSECEND  EQU   *
         DC    F'0'
         END   BCPLSTB
