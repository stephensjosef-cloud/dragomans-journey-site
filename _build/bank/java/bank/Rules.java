package bank;

/** Tonight's date and the rules the bank can change. */
record Rules(String date, boolean monthEnd, long overdraftFee, int overdraftFeesPerDay, long lateFee,
             long[] tierFrom, int[] tierRate) {

    /** Reads the bank's 80-column control card. */
    static Rules fromCard(String card) {
        long[] from = new long[3];
        int[] rate = new int[3];
        for (int i = 0; i < 3; i++) {
            int at = 20 + i * 17;
            from[i] = Long.parseLong(card.substring(at, at + 11));
            rate[i] = Integer.parseInt(card.substring(at + 11, at + 17));
        }
        return new Rules(card.substring(0, 8), card.charAt(8) == 'Y', Long.parseLong(card.substring(9, 14)),
                card.charAt(14) - '0', Long.parseLong(card.substring(15, 20)), from, rate);
    }

    /** The same rules on an ordinary day. */
    Rules on(String day) {
        return new Rules(day, false, overdraftFee, overdraftFeesPerDay, lateFee, tierFrom, tierRate);
    }

    /** The last tier the balance reaches. */
    int savingsRate(long balance) {
        int found = 0;
        for (int i = 0; i < tierFrom.length; i++) {
            if (balance >= tierFrom[i]) {
                found = tierRate[i];
            }
        }
        return found;
    }
}
