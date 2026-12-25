package bank;

import java.util.ArrayList;
import java.util.List;

/** Reads the mainframe's own files, byte for byte as BANKMAST.cpy and BANKTRAN.cpy lay them out. */
final class MainframeFile {
    private static final int ACCOUNT_LENGTH = 101;
    private static final int TRANSACTION_LENGTH = 50;

    private final byte[] bytes;
    private int at;

    private MainframeFile(byte[] bytes) {
        this.bytes = bytes;
    }

    static List<Account> accounts(byte[] bytes) {
        MainframeFile file = new MainframeFile(bytes);
        List<Account> out = new ArrayList<>();
        file.check(ACCOUNT_LENGTH);
        for (int start = 0; start < bytes.length; start += ACCOUNT_LENGTH) {
            file.at = start;
            out.add(file.account());
        }
        return out;
    }

    static List<Transaction> transactions(byte[] bytes) {
        MainframeFile file = new MainframeFile(bytes);
        List<Transaction> out = new ArrayList<>();
        file.check(TRANSACTION_LENGTH);
        for (int start = 0; start < bytes.length; start += TRANSACTION_LENGTH) {
            file.at = start;
            out.add(new Transaction(file.text(10), Integer.parseInt(file.text(6)), file.text(2), file.packed(6), file.text(26).strip()));
        }
        return out;
    }

    private void check(int length) {
        if (bytes.length % length != 0) {
            throw new IllegalArgumentException("The file is cut off partway through its last record.");
        }
    }

    private Account account() {
        Account a = new Account();
        a.number = text(10);
        a.holder = text(30).stripTrailing();
        a.kind = switch (text(1)) {
            case "D" -> Account.Kind.DEPOSIT;
            case "L" -> Account.Kind.LOAN;
            default -> throw new IllegalArgumentException("Account " + a.number + " is neither a deposit nor a loan.");
        };
        a.status = switch (text(1)) {
            case "A" -> Account.Status.ACTIVE;
            case "C" -> Account.Status.CLOSED;
            case "F" -> Account.Status.FROZEN;
            default -> throw new IllegalArgumentException("Account " + a.number + " has a status nobody defined.");
        };
        a.balance = packed(6);
        a.rate = (int) packed(4);
        a.daysOverdrawn = (short) ((bytes[at++] & 0xFF) << 8 | (bytes[at++] & 0xFF));
        a.lastActivity = text(8);
        a.accrued = packed(8);
        if (a.isDeposit()) {
            a.interestThisYear = packed(5);
            a.feesThisYear = packed(5);
            a.overdraftLimit = packed(4);
        } else {
            a.originalAmount = packed(6);
            a.termMonths = text(3);
            a.paidThisMonth = packed(6);
            a.paymentDue = packed(5);
        }
        return a;
    }

    private String text(int length) {
        StringBuilder out = new StringBuilder(length);
        for (int i = 0; i < length; i++) {
            out.append((char) (bytes[at++] & 0xFF));
        }
        return out.toString();
    }

    /** COMP-3: two digits to a byte, and the last half byte is the sign. */
    private long packed(int length) {
        long value = 0;
        for (int i = 0; i < length; i++) {
            int b = bytes[at++] & 0xFF;
            value = value * 10 + digit(b >> 4);
            if (i < length - 1) {
                value = value * 10 + digit(b & 0x0F);
            } else if ((b & 0x0F) == 0x0D || (b & 0x0F) == 0x0B) {
                value = -value;
            } else if ((b & 0x0F) < 0x0A) {
                throw new IllegalArgumentException("A packed number has no sign.");
            }
        }
        return value;
    }

    private static int digit(int half) {
        if (half > 9) {
            throw new IllegalArgumentException("A packed number holds something that isn't a digit.");
        }
        return half;
    }
}
