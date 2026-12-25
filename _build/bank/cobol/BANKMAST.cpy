      *================================================================
      * BANKMAST - ACCOUNT MASTER RECORD, 101 BYTES, FIXED
      * Made-up bank. No client data.
      *================================================================
       01  :PFX:-RECORD.
           05  :PFX:-NUMBER            PIC X(10).
           05  :PFX:-HOLDER-NAME       PIC X(30).
           05  :PFX:-TYPE-CODE         PIC X(01).
               88  :PFX:-DEPOSIT       VALUE 'D'.
               88  :PFX:-LOAN          VALUE 'L'.
           05  :PFX:-STATUS-CODE       PIC X(01).
               88  :PFX:-ACTIVE        VALUE 'A'.
               88  :PFX:-CLOSED        VALUE 'C'.
               88  :PFX:-FROZEN        VALUE 'F'.
           05  :PFX:-CURR-BAL          PIC S9(9)V99   COMP-3.
           05  :PFX:-APR-RATE          PIC S9(2)V9(5) COMP-3.
           05  :PFX:-OVERDRAFT-DAYS    PIC S9(4)      COMP.
           05  :PFX:-LAST-ACTIVITY     PIC 9(08).
           05  :PFX:-INT-ACCRUED       PIC S9(9)V9(6) COMP-3.
           05  :PFX:-DETAIL            PIC X(31).
      *    --- DETAIL is read one way for a deposit, one for a loan ---
           05  :PFX:-DEPOSIT-DETAIL REDEFINES :PFX:-DETAIL.
               10  :PFX:-INTEREST-YTD  PIC S9(7)V99   COMP-3.
               10  :PFX:-FEES-YTD      PIC S9(7)V99   COMP-3.
               10  :PFX:-OD-LIMIT      PIC S9(5)V99   COMP-3.
               10  FILLER              PIC X(17).
           05  :PFX:-LOAN-DETAIL REDEFINES :PFX:-DETAIL.
               10  :PFX:-ORIG-AMT      PIC S9(9)V99   COMP-3.
               10  :PFX:-TERM-MONTHS   PIC 9(03).
               10  :PFX:-PAID-MTD      PIC S9(9)V99   COMP-3.
               10  :PFX:-PAYMENT-DUE   PIC S9(7)V99   COMP-3.
               10  FILLER              PIC X(11).
