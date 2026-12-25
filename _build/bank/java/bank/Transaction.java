package bank;

/** One thing a customer did today. */
record Transaction(String account, int order, String code, long amount, String memo) {

    boolean moneyIn() {
        return code.equals("DP");
    }

    boolean moneyOut() {
        return code.equals("WD") || code.equals("CP") || code.equals("CK");
    }

    boolean loanPayment() {
        return code.equals("LP");
    }
}
