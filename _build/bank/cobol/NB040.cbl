       IDENTIFICATION DIVISION.
       PROGRAM-ID. NB040.
      *================================================================
      * NB040 - STEP 4 OF THE NIGHT: PRINT THE MORNING REPORT
      * The last lines prove the night: what the bank opened with,
      * plus and minus everything that moved, has to be what it
      * closed with.
      *================================================================
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT CARD-FILE    ASSIGN TO 'CARD.DAT'
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT TOTALS-FILE  ASSIGN TO 'TOTALS2.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT REJECT-FILE  ASSIGN TO 'REJECTS.DAT'
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT REPORT-FILE  ASSIGN TO 'REPORT.DAT'
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  CARD-FILE.
       COPY BANKCARD.
       FD  TOTALS-FILE.
       COPY BANKTOTL.
       FD  REJECT-FILE.
       01  REJECT-LINE                 PIC X(80).
       FD  REPORT-FILE.
       01  REPORT-LINE                 PIC X(80).
       WORKING-STORAGE SECTION.
       01  WS-FLAGS.
           05  WS-REJECT-EOF           PIC X(01)  VALUE 'N'.
               88  REJECTS-DONE        VALUE 'Y'.
       01  WS-PROOF                    PIC S9(13)V99  COMP-3.
       01  WS-HEAD.
           05  FILLER                  PIC X(16)
                                       VALUE 'NIGHTLY REPORT  '.
           05  H-DATE                  PIC 9999/99/99.
       01  WS-COUNT-LINE.
           05  C-LABEL                 PIC X(28).
           05  FILLER                  PIC X(14)  VALUE SPACES.
           05  C-COUNT                 PIC Z,ZZZ,ZZ9.
       01  WS-MONEY-LINE.
           05  M-LABEL                 PIC X(28).
           05  M-AMOUNT                PIC Z,ZZZ,ZZZ,ZZZ,ZZ9.99-.
       PROCEDURE DIVISION.
       0000-MAIN.
           OPEN INPUT CARD-FILE TOTALS-FILE REJECT-FILE
                OUTPUT REPORT-FILE
           READ CARD-FILE
               AT END DISPLAY 'NB040 NO CONTROL CARD' UPON STDERR
                      MOVE 16 TO RETURN-CODE
                      STOP RUN
           END-READ
           READ TOTALS-FILE
               AT END DISPLAY 'NB040 NO TOTALS FROM NB030' UPON STDERR
                      MOVE 16 TO RETURN-CODE
                      STOP RUN
           END-READ
           MOVE CARD-DATE TO H-DATE
           WRITE REPORT-LINE FROM WS-HEAD
           PERFORM 1000-COUNTS
           PERFORM 2000-DEPOSITS
           PERFORM 3000-LOANS
           PERFORM 4000-REJECTS
           CLOSE CARD-FILE TOTALS-FILE REJECT-FILE REPORT-FILE
           GOBACK.

       1000-COUNTS.
           PERFORM 9000-BLANK
           MOVE 'ACCOUNTS' TO C-LABEL
           MOVE T-ACCOUNTS TO C-COUNT
           WRITE REPORT-LINE FROM WS-COUNT-LINE
           MOVE 'TRANSACTIONS POSTED' TO C-LABEL
           MOVE T-POSTED TO C-COUNT
           WRITE REPORT-LINE FROM WS-COUNT-LINE
           MOVE 'TRANSACTIONS TURNED AWAY' TO C-LABEL
           MOVE T-REJECTED TO C-COUNT
           WRITE REPORT-LINE FROM WS-COUNT-LINE
           MOVE 'ACCOUNTS OVERDRAWN' TO C-LABEL
           MOVE T-OVERDRAWN TO C-COUNT
           WRITE REPORT-LINE FROM WS-COUNT-LINE
           MOVE 'OVERDRAFT FEES' TO C-LABEL
           MOVE T-FEE-COUNT TO C-COUNT
           WRITE REPORT-LINE FROM WS-COUNT-LINE
           MOVE 'LATE LOANS' TO C-LABEL
           MOVE T-LATE-COUNT TO C-COUNT
           WRITE REPORT-LINE FROM WS-COUNT-LINE.

       2000-DEPOSITS.
           PERFORM 9000-BLANK
           MOVE 'DEPOSITS, OPENING' TO M-LABEL
           MOVE T-DEP-OPEN TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE '  MONEY IN' TO M-LABEL
           MOVE T-DEP-IN TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE '  MONEY OUT' TO M-LABEL
           COMPUTE M-AMOUNT = ZERO - T-DEP-OUT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE '  OVERDRAFT FEES' TO M-LABEL
           COMPUTE M-AMOUNT = ZERO - T-DEP-FEES
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE '  INTEREST PAID' TO M-LABEL
           MOVE T-DEP-INTEREST TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE 'DEPOSITS, CLOSING' TO M-LABEL
           MOVE T-DEP-CLOSE TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           COMPUTE WS-PROOF = T-DEP-OPEN + T-DEP-IN - T-DEP-OUT
               - T-DEP-FEES + T-DEP-INTEREST - T-DEP-CLOSE
           PERFORM 9100-PROOF.

       3000-LOANS.
           PERFORM 9000-BLANK
           MOVE 'LOANS, OPENING' TO M-LABEL
           MOVE T-LOAN-OPEN TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE '  PAYMENTS' TO M-LABEL
           COMPUTE M-AMOUNT = ZERO - T-LOAN-PAID
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE '  LATE FEES' TO M-LABEL
           MOVE T-LOAN-LATE TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE '  INTEREST CHARGED' TO M-LABEL
           MOVE T-LOAN-INTEREST TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           MOVE 'LOANS, CLOSING' TO M-LABEL
           MOVE T-LOAN-CLOSE TO M-AMOUNT
           WRITE REPORT-LINE FROM WS-MONEY-LINE
           COMPUTE WS-PROOF = T-LOAN-OPEN - T-LOAN-PAID
               + T-LOAN-LATE + T-LOAN-INTEREST - T-LOAN-CLOSE
           PERFORM 9100-PROOF.

       4000-REJECTS.
           IF T-REJECTED > ZERO
               PERFORM 9000-BLANK
               MOVE 'TURNED AWAY' TO REPORT-LINE
               WRITE REPORT-LINE
               PERFORM 4100-READ-REJECT
               PERFORM UNTIL REJECTS-DONE
                   WRITE REPORT-LINE FROM REJECT-LINE
                   PERFORM 4100-READ-REJECT
               END-PERFORM
           END-IF.

       4100-READ-REJECT.
           READ REJECT-FILE
               AT END SET REJECTS-DONE TO TRUE
           END-READ.

       9000-BLANK.
           MOVE SPACES TO REPORT-LINE
           WRITE REPORT-LINE.

       9100-PROOF.
           IF WS-PROOF = ZERO
               MOVE '  IN BALANCE' TO REPORT-LINE
               WRITE REPORT-LINE
           ELSE
               MOVE '  OUT OF BALANCE BY' TO M-LABEL
               MOVE WS-PROOF TO M-AMOUNT
               WRITE REPORT-LINE FROM WS-MONEY-LINE
           END-IF.
