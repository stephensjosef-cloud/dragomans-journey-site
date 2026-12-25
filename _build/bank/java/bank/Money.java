package bank;

/** Whole-number money. Nothing in this system is ever a double. */
final class Money {
    static final int BALANCE_DIGITS = 11;
    static final int YEAR_DIGITS = 9;
    static final int ACCRUED_DIGITS = 15;

    private static final long[] POWERS = new long[19];

    static {
        POWERS[0] = 1;
        for (int i = 1; i < POWERS.length; i++) {
            POWERS[i] = POWERS[i - 1] * 10;
        }
    }

    private Money() { }

    static boolean fits(long value, int digits) {
        return Math.abs(value) < POWERS[digits];
    }

    /** Adds, unless the answer needs more digits than the field has. Then nothing changes. */
    static long addIfFits(long value, long amount, int digits) {
        long sum = value + amount;
        return fits(sum, digits) ? sum : value;
    }

    /** Divides and rounds to the nearest whole number. A half goes away from zero. */
    static long divideRounded(long value, long by) {
        long half = by / 2;
        // For an odd divisor there is no exact half, so whole-number half is still right.
        return value < 0 ? -((-value + half) / by) : (value + half) / by;
    }

    static String plain(long value, int decimals) {
        String digits = Long.toString(Math.abs(value));
        StringBuilder out = new StringBuilder(value < 0 ? "-" : "");
        for (int i = digits.length(); i <= decimals; i++) {
            out.append('0');
        }
        out.append(digits);
        return out.insert(out.length() - decimals, '.').toString();
    }

    /** 1,234.56 with the minus sign after it, right-aligned, the way the bank's reports print it. */
    static String printed(long cents, int width) {
        String text = commas(Math.abs(cents) / 100) + '.' + twoDigits((int) (Math.abs(cents) % 100)) + (cents < 0 ? '-' : ' ');
        return left(text, width);
    }

    static String commas(long whole) {
        StringBuilder out = new StringBuilder(Long.toString(whole));
        for (int i = out.length() - 3; i > 0; i -= 3) {
            out.insert(i, ',');
        }
        return out.toString();
    }

    static String left(String text, int width) {
        return " ".repeat(Math.max(0, width - text.length())) + text;
    }

    private static String twoDigits(int n) {
        return n < 10 ? "0" + n : Integer.toString(n);
    }
}
