package bank;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** The new system. Accounts live in memory, every change to a balance leaves an entry, and a night is one call. */
class Bank {
    record Rejected(Transaction transaction, String reason) { }

    /** What moved tonight. */
    static final class Totals {
        int accounts, posted, fees, overdrawn, late;
        long depositsOpen, moneyIn, moneyOut, overdraftFees, interestPaid, depositsClose;
        long loansOpen, payments, lateFees, interestCharged, loansClose;
        final List<Rejected> rejected = new ArrayList<>();
    }

    private final Map<String, Account> accounts = new LinkedHashMap<>();
    private final Map<Account, Integer> feesToday = new HashMap<>();
    private Totals totals = new Totals();
    private Rules rules;

    Bank(List<Account> from) {
        for (Account account : from) {
            accounts.put(account.number, account);
        }
    }

    Iterable<Account> accounts() {
        return accounts.values();
    }

    Account account(String number) {
        return accounts.get(number);
    }

    Totals totals() {
        return totals;
    }

    Rules rules() {
        return rules;
    }

    void runNight(Rules tonight, List<Transaction> transactions) {
        rules = tonight;
        totals = new Totals();
        feesToday.clear();
        for (Account account : accounts.values()) {
            totals.accounts++;
            if (account.isDeposit()) {
                totals.depositsOpen += account.balance;
            } else {
                totals.loansOpen += account.balance;
            }
        }
        post(transactions);
        for (Account account : accounts.values()) {
            countOverdrawn(account);
            if (account.status != Account.Status.CLOSED) {
                oneDayOfInterest(account);
                if (rules.monthEnd()) {
                    monthEnd(account);
                }
            }
            if (account.isDeposit()) {
                totals.depositsClose += account.balance;
            } else {
                totals.loansClose += account.balance;
            }
        }
    }

    private void post(List<Transaction> transactions) {
        List<Transaction> inOrder = new ArrayList<>(transactions);
        inOrder.sort(postingOrder());
        for (Transaction transaction : inOrder) {
            String no = postOne(transaction);
            if (no != null) {
                totals.rejected.add(new Rejected(transaction, no));
            }
        }
        totals.rejected.sort(Comparator.comparing((Rejected r) -> r.transaction().account())
                .thenComparingInt(r -> r.transaction().order()));
    }

    /** Posts one transaction the moment it arrives, day or night. The mainframe could only do this in a batch. */
    String postNow(String date, Transaction transaction) {
        if (!date.equals(rules.date())) {
            rules = rules.on(date);
            feesToday.clear();
        }
        return postOne(transaction);
    }

    /** Posts one transaction. Returns the reason if the bank turns it away. */
    private String postOne(Transaction transaction) {
        Account account = accounts.get(transaction.account());
        String no = account == null ? "NO SUCH ACCOUNT" : move(account, transaction);
        if (no == null) {
            totals.posted++;
            account.lastActivity = rules.date();
        }
        return no;
    }

    private String move(Account account, Transaction transaction) {
        long amount = transaction.amount();
        if (amount <= 0) {
            return "BAD AMOUNT";
        }
        if (account.status == Account.Status.CLOSED) {
            return "ACCOUNT CLOSED";
        }
        if (transaction.moneyIn() && account.isDeposit()) {
            if (!account.move(rules.date(), transaction.memo(), amount)) {
                return "TOO LARGE";
            }
            totals.moneyIn += amount;
            return null;
        }
        if (transaction.moneyOut() && account.isDeposit()) {
            return moneyOut(account, transaction);
        }
        if (transaction.loanPayment() && !account.isDeposit()) {
            if (amount > account.balance) {
                return "MORE THAN IS OWED";
            }
            account.move(rules.date(), transaction.memo(), -amount);
            account.paidThisMonth = Money.addIfFits(account.paidThisMonth, amount, Money.BALANCE_DIGITS);
            totals.payments += amount;
            return null;
        }
        return "WRONG KIND OF ACCOUNT";
    }

    private String moneyOut(Account account, Transaction transaction) {
        long after = account.balance - transaction.amount();
        if (!Money.fits(after, Money.BALANCE_DIGITS)) {
            return "TOO LARGE";
        }
        if (account.status == Account.Status.FROZEN) {
            return "ACCOUNT FROZEN";
        }
        if (after < 0 && after < -account.overdraftLimit) {
            return "OVER THE LIMIT";
        }
        account.move(rules.date(), transaction.memo(), -transaction.amount());
        totals.moneyOut += transaction.amount();

        int charged = feesToday.getOrDefault(account, 0);
        if (overdrawn(after) && feeAllowed(charged) && account.move(rules.date(), "Overdraft fee", -rules.overdraftFee())) {
            feesToday.put(account, charged + 1);
            account.feesThisYear = Money.addIfFits(account.feesThisYear, rules.overdraftFee(), Money.YEAR_DIGITS);
            totals.fees++;
            totals.overdraftFees += rules.overdraftFee();
        }
        return null;
    }

    private void countOverdrawn(Account account) {
        if (account.isDeposit() && account.balance < 0) {
            totals.overdrawn++;
            account.daysOverdrawn = (int) Money.addIfFits(account.daysOverdrawn, 1, 4);
        } else {
            account.daysOverdrawn = 0;
        }
    }

    private void oneDayOfInterest(Account account) {
        if (account.balance <= 0) {
            return;
        }
        int rate = account.isDeposit() ? rules.savingsRate(account.balance) : account.rate;
        // cents times hundred-thousandths is ten-millionths of a dollar; one more zero makes millionths.
        long day = rounded(account.balance * rate, daysInYear() * 10L);
        account.accrued = Money.addIfFits(account.accrued, day, Money.ACCRUED_DIGITS);
    }

    private void monthEnd(Account account) {
        long interest = Money.divideRounded(account.accrued, 10_000);
        if (!Money.fits(interest, Money.BALANCE_DIGITS)
                || interest != 0 && !account.move(rules.date(), account.isDeposit() ? "Interest paid" : "Interest charged", interest)) {
            interest = 0;
        }
        account.accrued = leftover(account.accrued, interest);
        if (account.isDeposit()) {
            totals.interestPaid += interest;
            account.interestThisYear = Money.addIfFits(account.interestThisYear, interest, Money.YEAR_DIGITS);
            return;
        }
        totals.interestCharged += interest;
        if (account.balance > 0 && account.paidThisMonth < account.paymentDue && account.move(rules.date(), "Late fee", rules.lateFee())) {
            totals.late++;
            totals.lateFees += rules.lateFee();
        }
        account.paidThisMonth = 0;
    }

    // The six small decisions below are the ones people get wrong. BrokenBank gets them wrong on purpose.

    Comparator<Transaction> postingOrder() {
        return Comparator.comparingInt(Transaction::order);
    }

    boolean overdrawn(long balance) {
        return balance < 0;
    }

    boolean feeAllowed(int chargedToday) {
        return chargedToday < rules.overdraftFeesPerDay();
    }

    int daysInYear() {
        return 365;
    }

    long rounded(long value, long by) {
        return Money.divideRounded(value, by);
    }

    /** Millionths still owed after whole cents are paid. They wait for next month. */
    long leftover(long accrued, long paidCents) {
        return accrued - paidCents * 10_000;
    }
}
