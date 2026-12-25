      *================================================================
      * BANKTRAN - ONE TRANSACTION, 50 BYTES, FIXED
      *================================================================
       01  :PFX:-RECORD.
           05  :PFX:-ACCT              PIC X(10).
           05  :PFX:-SEQ               PIC 9(06).
           05  :PFX:-CODE              PIC X(02).
               88  :PFX:-MONEY-IN      VALUE 'DP'.
               88  :PFX:-MONEY-OUT     VALUE 'WD' 'CP' 'CK'.
               88  :PFX:-LOAN-PAYMENT  VALUE 'LP'.
           05  :PFX:-AMOUNT            PIC S9(9)V99   COMP-3.
           05  :PFX:-MEMO              PIC X(26).
