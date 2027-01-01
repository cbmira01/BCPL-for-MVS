* NCCOGLB - NATIVE COROUTINE BRIDGE SECTION (NC.2).
* Lets the section address table of a native (CBRCOMP) program
* register the three assembler entries of BOOT_OBJ(BCPLCO):
* G!298 CO2INIT, G!299 CHANGECO, G!300 CO3DROP. No runtime member
* changes. Link with BOOT(BCPLCO) and list NCCOGLB in the table.
*
* The layout is the one BCPLSECT imports: a 40-byte prefix with the
* section length at offset 10, three stubs, then the trailer (a
* sentinel of the largest byte offset and 0, then offset/address
* pairs). Listed addresses must lie inside the section, so each
* entry is a stub. A stub is entered with R4 = its own address
* (BCPL call), loads the real entry from its own word into R4 and
* branches: BCPLCO sees the state of a direct call.
* Proven in NC.1 (JOB 5987) with the accepted CO.3 programs.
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
