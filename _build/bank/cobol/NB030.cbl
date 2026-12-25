       IDENTIFICATION DIVISION.
       PROGRAM-ID. NB030.
      *================================================================
      * NB030 - STEP 3 OF THE NIGHT: INTEREST, AND MONTH END
      * Every night each account earns or owes one day of interest,
      * kept to a millionth of a dollar. On the last night of the
      * month it is rounded to cents and moved into the balance, and
      * what the rounding left over stays for next month.
      *================================================================
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT CARD-FILE    ASSIGN TO 'CARD.DAT'
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT MID-MASTER   ASSIGN TO 'MIDMAST.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT NEW-MASTER   ASSIGN TO 'NEWMAST.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT TOTALS-IN    ASSIGN TO 'TOTALS1.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT TOTALS-OUT   ASSIGN TO 'TOTALS2.DAT'
               ORGANIZATION IS SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  CARD-FILE.
       COPY BANKCARD.
       FD  MID-MASTER.
       COPY BANKMAST REPLACING ==:PFX:== BY ==ACCT==.
       FD  NEW-MASTER.
       01  NEW-MASTER-RECORD           PIC X(101).
       FD  TOTALS-IN.
       01  TOTALS-IN-RECORD            PIC X(130).
       FD  TOTALS-OUT.
       01  TOTALS-OUT-RECORD           PIC X(130).
       WORKING-STORAGE SECTION.
       COPY BANKTOTL.
       01  WS-FLAGS.
           05  WS-MASTER-EOF           PIC X(01)  VALUE 'N'.
               88  MASTER-DONE         VALUE 'Y'.
       01  WS-WORK.
           05  WS-TIER                 PIC 9(01).
           05  WS-RATE                 PIC S9(2)V9(5) COMP-3.
           05  WS-DAY-INTEREST         PIC S9(9)V9(6) COMP-3.
           05  WS-MONTH-INTEREST       PIC S9(9)V99   COMP-3.
       PROCEDURE DIVISION.
       0000-MAIN.
           OPEN INPUT CARD-FILE MID-MASTER TOTALS-IN
                OUTPUT NEW-MASTER TOTALS-OUT
           READ CARD-FILE
               AT END DISPLAY 'NB030 NO CONTROL CARD' UPON STDERR
                      MOVE 16 TO RETURN-CODE
                      STOP RUN
           END-READ
           READ TOTALS-IN INTO TOTL-RECORD
               AT END DISPLAY 'NB030 NO TOTALS FROM NB020' UPON STDERR
                      MOVE 16 TO RETURN-CODE
                      STOP RUN
           END-READ
           PERFORM 1000-READ-MASTER
           PERFORM UNTIL MASTER-DONE
               PERFORM 2000-ONE-ACCOUNT
               PERFORM 1000-READ-MASTER
           END-PERFORM
           WRITE TOTALS-OUT-RECORD FROM TOTL-RECORD
           CLOSE CARD-FILE MID-MASTER TOTALS-IN
                 NEW-MASTER TOTALS-OUT
           GOBACK.

       1000-READ-MASTER.
           READ MID-MASTER
               AT END SET MASTER-DONE TO TRUE
           END-READ.

       2000-ONE-ACCOUNT.
           IF NOT ACCT-CLOSED
               PERFORM 2100-ONE-DAY
               IF MONTH-END-TONIGHT
                   PERFORM 2200-MONTH-END
               END-IF
           END-IF
           IF ACCT-DEPOSIT
               ADD ACCT-CURR-BAL TO T-DEP-CLOSE
           ELSE
               ADD ACCT-CURR-BAL TO T-LOAN-CLOSE
           END-IF
           WRITE NEW-MASTER-RECORD FROM ACCT-RECORD.

       2100-ONE-DAY.
           MOVE ZERO TO WS-RATE
           IF ACCT-LOAN
               MOVE ACCT-APR-RATE TO WS-RATE
           ELSE
               PERFORM VARYING WS-TIER FROM 1 BY 1 UNTIL WS-TIER > 3
                   IF ACCT-CURR-BAL NOT < CARD-TIER-FROM (WS-TIER)
                       MOVE CARD-TIER-RATE (WS-TIER) TO WS-RATE
                   END-IF
               END-PERFORM
           END-IF
           IF ACCT-CURR-BAL > ZERO
               COMPUTE WS-DAY-INTEREST ROUNDED =
                   ACCT-CURR-BAL * WS-RATE / 365
               ADD WS-DAY-INTEREST TO ACCT-INT-ACCRUED
                   ON SIZE ERROR CONTINUE
               END-ADD
           END-IF.

       2200-MONTH-END.
           COMPUTE WS-MONTH-INTEREST ROUNDED = ACCT-INT-ACCRUED
               ON SIZE ERROR
                   MOVE ZERO TO WS-MONTH-INTEREST
           END-COMPUTE
           ADD WS-MONTH-INTEREST TO ACCT-CURR-BAL
               ON SIZE ERROR
                   MOVE ZERO TO WS-MONTH-INTEREST
           END-ADD
           SUBTRACT WS-MONTH-INTEREST FROM ACCT-INT-ACCRUED
           IF ACCT-DEPOSIT
               ADD WS-MONTH-INTEREST TO T-DEP-INTEREST
               ADD WS-MONTH-INTEREST TO ACCT-INTEREST-YTD
                   ON SIZE ERROR CONTINUE
               END-ADD
           ELSE
               ADD WS-MONTH-INTEREST TO T-LOAN-INTEREST
               IF ACCT-CURR-BAL > ZERO
                   AND ACCT-PAID-MTD < ACCT-PAYMENT-DUE
                   PERFORM 2210-LATE-FEE
               END-IF
               MOVE ZERO TO ACCT-PAID-MTD
           END-IF.

       2210-LATE-FEE.
           ADD CARD-LATE-FEE TO ACCT-CURR-BAL
               ON SIZE ERROR
                   CONTINUE
               NOT ON SIZE ERROR
                   ADD 1 TO T-LATE-COUNT
                   ADD CARD-LATE-FEE TO T-LOAN-LATE
           END-ADD.
