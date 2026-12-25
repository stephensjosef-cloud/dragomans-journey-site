package bank;

/** One line of the program, written wrong on purpose. The visitor switches these on. */
enum Swap {
    /** Drops the last fraction of a cent where the mainframe rounds it. */
    ROUND_DOWN,
    /** Charges interest on a 360-day year. */
    YEAR_360,
    /** Counts a balance of exactly zero as overdrawn. */
    ZERO_IS_OVERDRAWN,
    /** Forgets that a day has a limit on overdraft fees. */
    NO_FEE_LIMIT,
    /** Takes the day's money out before it puts the day's money in. */
    OUT_BEFORE_IN,
    /** Throws away what month-end rounding left over. */
    LOSE_THE_LEFTOVER
}
