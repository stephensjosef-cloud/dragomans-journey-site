       IDENTIFICATION DIVISION.
       PROGRAM-ID. NB010.
      *================================================================
      * NB010 - STEP 1 OF THE NIGHT: SORT THE DAY'S TRANSACTIONS
      * By account, then by the order they came in.
      *================================================================
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT TRANS-IN     ASSIGN TO 'TRANIN.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT TRANS-SORTED ASSIGN TO 'TRANSRT.DAT'
               ORGANIZATION IS SEQUENTIAL.
           SELECT SORT-WORK    ASSIGN TO 'SORTWK1'.
       DATA DIVISION.
       FILE SECTION.
       FD  TRANS-IN.
       01  TRANS-IN-RECORD             PIC X(50).
       FD  TRANS-SORTED.
       01  TRANS-SORTED-RECORD         PIC X(50).
       SD  SORT-WORK.
       COPY BANKTRAN REPLACING ==:PFX:== BY ==SRT==.
       PROCEDURE DIVISION.
       0000-MAIN.
           SORT SORT-WORK
               ON ASCENDING KEY SRT-ACCT SRT-SEQ
               USING TRANS-IN
               GIVING TRANS-SORTED
           GOBACK.
