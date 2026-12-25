      *================================================================
      * BANKTOTL - TONIGHT'S TOTALS, HANDED FROM STEP TO STEP
      *================================================================
       01  TOTL-RECORD.
           05  T-ACCOUNTS              PIC 9(07).
           05  T-POSTED                PIC 9(07).
           05  T-REJECTED              PIC 9(07).
           05  T-FEE-COUNT             PIC 9(07).
           05  T-OVERDRAWN             PIC 9(07).
           05  T-LATE-COUNT            PIC 9(07).
           05  T-DEP-OPEN              PIC S9(13)V99  COMP-3.
           05  T-DEP-IN                PIC S9(13)V99  COMP-3.
           05  T-DEP-OUT               PIC S9(13)V99  COMP-3.
           05  T-DEP-FEES              PIC S9(13)V99  COMP-3.
           05  T-DEP-INTEREST          PIC S9(13)V99  COMP-3.
           05  T-DEP-CLOSE             PIC S9(13)V99  COMP-3.
           05  T-LOAN-OPEN             PIC S9(13)V99  COMP-3.
           05  T-LOAN-PAID             PIC S9(13)V99  COMP-3.
           05  T-LOAN-LATE             PIC S9(13)V99  COMP-3.
           05  T-LOAN-INTEREST         PIC S9(13)V99  COMP-3.
           05  T-LOAN-CLOSE            PIC S9(13)V99  COMP-3.
