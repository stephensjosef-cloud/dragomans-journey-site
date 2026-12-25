       IDENTIFICATION DIVISION.
       PROGRAM-ID. NB020.
      *================================================================
      * NB020 - STEP 2 OF THE NIGHT: POST THE TRANSACTIONS
      * Old master and sorted transactions in, new master out. Both
      * files are in account order, so the program walks them side by
      * side and never goes back.
      *================================================================
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT CARD-FILE    ASSIGN TO 'CARD.DAT'
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT OLD-MASTER   ASSIGN TO 'OLDMAST.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT TRANS-FILE   ASSIGN TO 'TRANSRT.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT NEW-MASTER   ASSIGN TO 'MIDMAST.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT REJECT-FILE  ASSIGN TO 'REJECTS.DAT'
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT TOTALS-FILE  ASSIGN TO 'TOTALS1.DAT'
               ORGANIZATION IS SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  CARD-FILE.
       COPY BANKCARD.
       FD  OLD-MASTER.
       COPY BANKMAST REPLACING ==:PFX:== BY ==ACCT==.
       FD  TRANS-FILE.
       COPY BANKTRAN REPLACING ==:PFX:== BY ==TRN==.
       FD  NEW-MASTER.
       01  NEW-MASTER-RECORD           PIC X(101).
       FD  REJECT-FILE.
       01  REJECT-LINE                 PIC X(80).
       FD  TOTALS-FILE.
       COPY BANKTOTL.
       WORKING-STORAGE SECTION.
       01  WS-FLAGS.
           05  WS-MASTER-EOF           PIC X(01)  VALUE 'N'.
               88  MASTER-DONE         VALUE 'Y'.
           05  WS-TRANS-EOF            PIC X(01)  VALUE 'N'.
               88  TRANS-DONE          VALUE 'Y'.
       01  WS-WORK.
           05  WS-NEW-BAL              PIC S9(9)V99   COMP-3.
           05  WS-LOWEST-BAL           PIC S9(9)V99   COMP-3.
           05  WS-FEES-TODAY           PIC 9(03)      COMP-3.
           05  WS-REASON               PIC X(24).
           05  WS-AMOUNT-ED            PIC ZZZ,ZZZ,ZZ9.99-.
       PROCEDURE DIVISION.
       0000-MAIN.
           OPEN INPUT CARD-FILE OLD-MASTER TRANS-FILE
                OUTPUT NEW-MASTER REJECT-FILE TOTALS-FILE
           READ CARD-FILE
               AT END DISPLAY 'NB020 NO CONTROL CARD' UPON STDERR
                      MOVE 16 TO RETURN-CODE
                      STOP RUN
           END-READ
           INITIALIZE TOTL-RECORD
           PERFORM 1000-READ-MASTER
           PERFORM 1100-READ-TRANS
           PERFORM 2000-ONE-ACCOUNT UNTIL MASTER-DONE
           PERFORM UNTIL TRANS-DONE
               MOVE 'NO SUCH ACCOUNT' TO WS-REASON
               PERFORM 3900-REJECT
               PERFORM 1100-READ-TRANS
           END-PERFORM
           WRITE TOTL-RECORD
           CLOSE CARD-FILE OLD-MASTER TRANS-FILE
                 NEW-MASTER REJECT-FILE TOTALS-FILE
           GOBACK.

       1000-READ-MASTER.
           READ OLD-MASTER
               AT END SET MASTER-DONE TO TRUE
           END-READ.

       1100-READ-TRANS.
           READ TRANS-FILE
               AT END SET TRANS-DONE TO TRUE
           END-READ.

       2000-ONE-ACCOUNT.
           ADD 1 TO T-ACCOUNTS
           MOVE ZERO TO WS-FEES-TODAY
           IF ACCT-DEPOSIT
               ADD ACCT-CURR-BAL TO T-DEP-OPEN
           ELSE
               ADD ACCT-CURR-BAL TO T-LOAN-OPEN
           END-IF
           PERFORM UNTIL TRANS-DONE OR TRN-ACCT > ACCT-NUMBER
               MOVE SPACES TO WS-REASON
               IF TRN-ACCT < ACCT-NUMBER
                   MOVE 'NO SUCH ACCOUNT' TO WS-REASON
               ELSE
                   PERFORM 3000-POST
               END-IF
               IF WS-REASON = SPACES
                   ADD 1 TO T-POSTED
                   MOVE CARD-DATE TO ACCT-LAST-ACTIVITY
               ELSE
                   PERFORM 3900-REJECT
               END-IF
               PERFORM 1100-READ-TRANS
           END-PERFORM
           IF ACCT-DEPOSIT AND ACCT-CURR-BAL < ZERO
               ADD 1 TO T-OVERDRAWN
               IF ACCT-OVERDRAFT-DAYS < 9999
                   ADD 1 TO ACCT-OVERDRAFT-DAYS
               END-IF
           ELSE
               MOVE ZERO TO ACCT-OVERDRAFT-DAYS
           END-IF
           WRITE NEW-MASTER-RECORD FROM ACCT-RECORD
           PERFORM 1000-READ-MASTER.

       3000-POST.
           EVALUATE TRUE
               WHEN TRN-AMOUNT NOT > ZERO
                   MOVE 'BAD AMOUNT' TO WS-REASON
               WHEN ACCT-CLOSED
                   MOVE 'ACCOUNT CLOSED' TO WS-REASON
               WHEN TRN-MONEY-IN AND ACCT-DEPOSIT
                   PERFORM 3100-MONEY-IN
               WHEN TRN-MONEY-OUT AND ACCT-DEPOSIT
                   PERFORM 3200-MONEY-OUT
               WHEN TRN-LOAN-PAYMENT AND ACCT-LOAN
                   PERFORM 3300-LOAN-PAYMENT
               WHEN OTHER
                   MOVE 'WRONG KIND OF ACCOUNT' TO WS-REASON
           END-EVALUATE.

       3100-MONEY-IN.
           ADD TRN-AMOUNT TO ACCT-CURR-BAL
               ON SIZE ERROR
                   MOVE 'TOO LARGE' TO WS-REASON
               NOT ON SIZE ERROR
                   ADD TRN-AMOUNT TO T-DEP-IN
           END-ADD.

       3200-MONEY-OUT.
           COMPUTE WS-LOWEST-BAL = ZERO - ACCT-OD-LIMIT
           COMPUTE WS-NEW-BAL = ACCT-CURR-BAL - TRN-AMOUNT
               ON SIZE ERROR
                   MOVE 'TOO LARGE' TO WS-REASON
           END-COMPUTE
           EVALUATE TRUE
               WHEN WS-REASON NOT = SPACES
                   CONTINUE
               WHEN ACCT-FROZEN
                   MOVE 'ACCOUNT FROZEN' TO WS-REASON
               WHEN WS-NEW-BAL < ZERO AND WS-NEW-BAL < WS-LOWEST-BAL
                   MOVE 'OVER THE LIMIT' TO WS-REASON
               WHEN OTHER
                   MOVE WS-NEW-BAL TO ACCT-CURR-BAL
                   ADD TRN-AMOUNT TO T-DEP-OUT
                   IF ACCT-CURR-BAL < ZERO
                       AND WS-FEES-TODAY < CARD-OD-FEE-MAX
                       PERFORM 3210-OVERDRAFT-FEE
                   END-IF
           END-EVALUATE.

       3210-OVERDRAFT-FEE.
           SUBTRACT CARD-OD-FEE FROM ACCT-CURR-BAL
               ON SIZE ERROR
                   CONTINUE
               NOT ON SIZE ERROR
                   ADD 1 TO WS-FEES-TODAY
                   ADD 1 TO T-FEE-COUNT
                   ADD CARD-OD-FEE TO T-DEP-FEES
                   ADD CARD-OD-FEE TO ACCT-FEES-YTD
                       ON SIZE ERROR CONTINUE
                   END-ADD
           END-SUBTRACT.

       3300-LOAN-PAYMENT.
           IF TRN-AMOUNT > ACCT-CURR-BAL
               MOVE 'MORE THAN IS OWED' TO WS-REASON
           ELSE
               SUBTRACT TRN-AMOUNT FROM ACCT-CURR-BAL
               ADD TRN-AMOUNT TO T-LOAN-PAID
               ADD TRN-AMOUNT TO ACCT-PAID-MTD
                   ON SIZE ERROR CONTINUE
               END-ADD
           END-IF.

       3900-REJECT.
           ADD 1 TO T-REJECTED
           MOVE TRN-AMOUNT TO WS-AMOUNT-ED
           MOVE SPACES TO REJECT-LINE
           STRING TRN-ACCT        DELIMITED BY SIZE
                  ' '             DELIMITED BY SIZE
                  TRN-SEQ         DELIMITED BY SIZE
                  ' '             DELIMITED BY SIZE
                  TRN-CODE        DELIMITED BY SIZE
                  ' '             DELIMITED BY SIZE
                  WS-AMOUNT-ED    DELIMITED BY SIZE
                  '  '            DELIMITED BY SIZE
                  WS-REASON       DELIMITED BY SIZE
                  INTO REJECT-LINE
           END-STRING
           WRITE REJECT-LINE.
