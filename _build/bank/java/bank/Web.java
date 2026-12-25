package bank;

import org.teavm.jso.JSExport;

/** What the web page can ask the new system to do. */
public final class Web {
    private static BrokenBank bank;

    private Web() { }

    public static void main(String[] args) { }

    @JSExport
    public static void open(byte[] master) {
        bank = new BrokenBank(MainframeFile.accounts(master));
    }

    @JSExport
    public static void swap(String name, boolean on) {
        if (on) {
            bank.swaps.add(Swap.valueOf(name));
        } else {
            bank.swaps.remove(Swap.valueOf(name));
        }
    }

    @JSExport
    public static void night(String card, byte[] transactions) {
        bank.runNight(Rules.fromCard(card), MainframeFile.transactions(transactions));
    }

    @JSExport
    public static String table() {
        return Paper.table(bank);
    }

    @JSExport
    public static String report() {
        return Paper.report(bank);
    }

    /** Posts one transaction right now. Returns why not, or nothing. */
    @JSExport
    public static String now(String date, String number, String code, String cents, String memo) {
        String no = bank.postNow(date, new Transaction(number, 1, code, Long.parseLong(cents), memo));
        return no == null ? "" : no;
    }

    /** Where one account stands this second: balance, interest not paid yet, then this year's fees and interest, and days overdrawn. */
    @JSExport
    public static String standing(String number) {
        Account a = bank.account(number);
        return a.balance + "\t" + a.accrued + "\t" + a.feesThisYear + "\t" + a.interestThisYear + "\t" + a.daysOverdrawn;
    }

    /** Why an account's balance is what it is, one line for each thing that ever moved it. */
    @JSExport
    public static String why(String number) {
        StringBuilder out = new StringBuilder();
        for (Account.Entry e : bank.account(number).history) {
            out.append(e.date()).append('\t').append(e.what()).append('\t').append(e.amount()).append('\t').append(e.balance()).append('\n');
        }
        return out.toString();
    }
}
