package bank;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;
import java.util.Set;

/** The same bank with lines the visitor can swap for wrong ones. With nothing switched on, it is Bank. */
final class BrokenBank extends Bank {
    final Set<Swap> swaps = EnumSet.noneOf(Swap.class);

    BrokenBank(List<Account> from) {
        super(from);
    }

    @Override
    Comparator<Transaction> postingOrder() {
        return swaps.contains(Swap.OUT_BEFORE_IN)
                ? Comparator.comparing(Transaction::moneyIn).thenComparing(super.postingOrder())
                : super.postingOrder();
    }

    @Override
    boolean overdrawn(long balance) {
        return swaps.contains(Swap.ZERO_IS_OVERDRAWN) ? balance <= 0 : super.overdrawn(balance);
    }

    @Override
    boolean feeAllowed(int chargedToday) {
        return swaps.contains(Swap.NO_FEE_LIMIT) || super.feeAllowed(chargedToday);
    }

    @Override
    int daysInYear() {
        return swaps.contains(Swap.YEAR_360) ? 360 : super.daysInYear();
    }

    @Override
    long rounded(long value, long by) {
        return swaps.contains(Swap.ROUND_DOWN) ? value / by : super.rounded(value, by);
    }

    @Override
    long leftover(long accrued, long paidCents) {
        return swaps.contains(Swap.LOSE_THE_LEFTOVER) ? 0 : super.leftover(accrued, paidCents);
    }
}
