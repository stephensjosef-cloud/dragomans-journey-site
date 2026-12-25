      *================================================================
      * BANKCARD - THE CONTROL CARD, 80 COLUMNS
      * Tonight's date and the rules the bank can change.
      *================================================================
       01  CARD-RECORD.
           05  CARD-DATE               PIC 9(08).
           05  CARD-MONTH-END          PIC X(01).
               88  MONTH-END-TONIGHT   VALUE 'Y'.
           05  CARD-OD-FEE             PIC 9(03)V99.
           05  CARD-OD-FEE-MAX         PIC 9(01).
           05  CARD-LATE-FEE           PIC 9(03)V99.
           05  CARD-TIER OCCURS 3 TIMES.
               10  CARD-TIER-FROM      PIC 9(09)V99.
               10  CARD-TIER-RATE      PIC 9(01)V9(05).
           05  FILLER                  PIC X(09).
