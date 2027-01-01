* NC.1 PROBE B ONLY. JOB-PRIVATE. NOT A RUNTIME MEMBER. NOT INSTALLED.
* A hand-built section in the layout BCPLSECT imports (see NC.0 record):
* 40-byte prefix with the length at offset 10, three stubs, then the
* trailer: a sentinel (largest offset, 0) and (byte offset, address) pairs.
* Each stub is entered with R4 = its own address (BCPL call); it loads
* the real entry from its own word into R4 and branches, so BCPLCO sees
* exactly the state of a direct call. Addresses must lie inside the
* section, which is why the assembler entries cannot be listed directly.
NCCOGLB  CSECT
         EXTRN CO2INIT,CHANGECO,CO3DROP
         DC    10X'00'
         DC    H'112'
         DC    28X'00'
S298     L     4,8(0,4)
         BR    4
         DC    H'0'
         DC    A(CO2INIT)
S299     L     4,8(0,4)
         BR    4
         DC    H'0'
         DC    A(CHANGECO)
S300     L     4,8(0,4)
         BR    4
         DC    H'0'
         DC    A(CO3DROP)
         DC    H'0,0'
         DC    F'1200'
         DC    F'0'
         DC    F'1192'
         DC    A(S298)
         DC    F'1196'
         DC    A(S299)
         DC    F'1200'
         DC    A(S300)
         END   NCCOGLB
