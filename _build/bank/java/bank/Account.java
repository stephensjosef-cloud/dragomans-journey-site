package bank;

import java.util.ArrayList;
import java.util.List;

/** One account. Money is whole cents; interest waiting to be paid is whole millionths of a dollar. */
final class Account {
    enum Kind { DEPOSIT, LOAN }
    enum Status { ACTIVE, CLOSED, FROZEN }

    /** One thing that happened to the balance, in the order it happened. */
    record Entry(String date, String what, long amount, long balance) { }

    String number;
    String holder;
    Kind kind;
    Status status;
    long balance;
    int rate;               // loans only, in hundred-thousandths: 6875 is 6.875%
    int daysOverdrawn;
    String lastActivity;
    long accrued;

    long interestThisYear;  // deposits
    long feesThisYear;
    long overdraftLimit;

    long originalAmount;    // loans
    String termMonths;
    long paidThisMonth;
    long paymentDue;

    /** Every change to the balance since the account came over. The mainframe never kept this. */
    final List<Entry> history = new ArrayList<>();

    boolean isDeposit() {
        return kind == Kind.DEPOSIT;
    }

    /** Moves the balance and remembers why. Says no if the result is too big for the bank's books. */
    boolean move(String date, String what, long amount) {
        long after = balance + amount;
        if (!Money.fits(after, Money.BALANCE_DIGITS)) {
            return false;
        }
        balance = after;
        history.add(new Entry(date, what, amount, after));
        return true;
    }
}
