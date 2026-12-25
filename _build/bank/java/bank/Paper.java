package bank;

/** What the new system writes: the accounts as a table, and the same morning report the bank has always read. */
final class Paper {
    private Paper() { }

    static String table(Bank bank) {
        StringBuilder out = new StringBuilder(1 << 20);
        out.append("Acct_Number,Acct_Holder_Name,Acct_Type_Code,Acct_Status_Code,Acct_Curr_Bal,Acct_Apr_Rate,"
                + "Acct_Overdraft_Days,Acct_Last_Activity,Acct_Int_Accrued,Acct_Interest_Ytd,Acct_Fees_Ytd,Acct_Od_Limit,"
                + "Acct_Orig_Amt,Acct_Term_Months,Acct_Paid_Mtd,Acct_Payment_Due\n");
        for (Account a : bank.accounts()) {
            out.append(a.number).append(',').append(a.holder).append(',').append(a.isDeposit() ? 'D' : 'L').append(',')
                    .append(a.status.name().charAt(0)).append(',').append(Money.plain(a.balance, 2)).append(',')
                    .append(Money.plain(a.rate, 5)).append(',').append(a.daysOverdrawn).append(',')
                    .append(a.lastActivity).append(',').append(Money.plain(a.accrued, 6)).append(',');
            if (a.isDeposit()) {
                out.append(Money.plain(a.interestThisYear, 2)).append(',').append(Money.plain(a.feesThisYear, 2)).append(',')
                        .append(Money.plain(a.overdraftLimit, 2)).append(",,,,\n");
            } else {
                out.append(",,,").append(Money.plain(a.originalAmount, 2)).append(',').append(a.termMonths).append(',')
                        .append(Money.plain(a.paidThisMonth, 2)).append(',').append(Money.plain(a.paymentDue, 2)).append('\n');
            }
        }
        return out.toString();
    }

    static String report(Bank bank) {
        Bank.Totals t = bank.totals();
        String date = bank.rules().date();
        StringBuilder out = new StringBuilder();
        line(out, "NIGHTLY REPORT  " + date.substring(0, 4) + '/' + date.substring(4, 6) + '/' + date.substring(6));
        line(out, "");
        count(out, "ACCOUNTS", t.accounts);
        count(out, "TRANSACTIONS POSTED", t.posted);
        count(out, "TRANSACTIONS TURNED AWAY", t.rejected.size());
        count(out, "ACCOUNTS OVERDRAWN", t.overdrawn);
        count(out, "OVERDRAFT FEES", t.fees);
        count(out, "LATE LOANS", t.late);
        line(out, "");
        money(out, "DEPOSITS, OPENING", t.depositsOpen);
        money(out, "  MONEY IN", t.moneyIn);
        money(out, "  MONEY OUT", -t.moneyOut);
        money(out, "  OVERDRAFT FEES", -t.overdraftFees);
        money(out, "  INTEREST PAID", t.interestPaid);
        money(out, "DEPOSITS, CLOSING", t.depositsClose);
        proof(out, t.depositsOpen + t.moneyIn - t.moneyOut - t.overdraftFees + t.interestPaid - t.depositsClose);
        line(out, "");
        money(out, "LOANS, OPENING", t.loansOpen);
        money(out, "  PAYMENTS", -t.payments);
        money(out, "  LATE FEES", t.lateFees);
        money(out, "  INTEREST CHARGED", t.interestCharged);
        money(out, "LOANS, CLOSING", t.loansClose);
        proof(out, t.loansOpen - t.payments + t.lateFees + t.interestCharged - t.loansClose);
        if (!t.rejected.isEmpty()) {
            line(out, "");
            line(out, "TURNED AWAY");
            for (Bank.Rejected r : t.rejected) {
                Transaction x = r.transaction();
                String order = Integer.toString(x.order());
                line(out, x.account() + ' ' + "0".repeat(6 - order.length()) + order + ' ' + x.code() + ' '
                        + Money.printed(x.amount(), 15) + "  " + r.reason());
            }
        }
        return out.toString();
    }

    private static void count(StringBuilder out, String label, int n) {
        line(out, label + " ".repeat(42 - label.length()) + Money.left(Money.commas(n), 9));
    }

    private static void money(StringBuilder out, String label, long cents) {
        line(out, label + " ".repeat(28 - label.length()) + Money.printed(cents, 21));
    }

    private static void proof(StringBuilder out, long off) {
        if (off == 0) {
            line(out, "  IN BALANCE");
        } else {
            money(out, "  OUT OF BALANCE BY", off);
        }
    }

    /** The mainframe's line files drop the spaces at the end of a line, so this does too. */
    private static void line(StringBuilder out, String text) {
        out.append(text.stripTrailing()).append('\n');
    }
}
