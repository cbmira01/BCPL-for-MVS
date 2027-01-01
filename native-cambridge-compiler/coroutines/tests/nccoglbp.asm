* NCCOGLBP - TEST-ONLY BRIDGE SECTION (NC.2), NOT FOR APPLICATIONS.
* Same layout and stubs as NCCOGLB, plus a fourth stub: G!301 CO4PROB,
* the CO.4 live-inspection probe that cases 187 to 189 call. The probe
* is not part of BOOT_OBJ(BCPLCO); the test job assembles a private
* copy of BCPLCO with the accepted probe source (co4probe.inc) merged
* in, as the bootstrap CO.4 batch did. Nothing is installed.
* Layout: 40-byte prefix, four 12-byte stubs, then the trailer (the
* sentinel pair 1204/0 and four offset/address pairs): 128 bytes.
NCCOGLBP CSECT
         EXTRN CO2INIT,CHANGECO,CO3DROP,CO4PROB
         DC    10X'00'
         DC    H'128'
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
S301     L     4,8(0,4)
         BR    4
         DC    H'0'
         DC    A(CO4PROB)
         DC    F'1204'
         DC    F'0'
         DC    F'1192'
         DC    A(S298)
         DC    F'1196'
         DC    A(S299)
         DC    F'1200'
         DC    A(S300)
         DC    F'1204'
         DC    A(S301)
         END   NCCOGLBP
