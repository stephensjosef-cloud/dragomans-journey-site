package bank;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;

/**
 * Runs nights from files, for testing against the COBOL on an ordinary computer.
 * Usage: java bank.Main FOLDER NIGHTS, with master.dat, card-N.dat and tran-N.dat in the folder.
 */
final class Main {
    private Main() { }

    public static void main(String[] args) throws IOException {
        Path folder = Path.of(args[0]);
        BrokenBank bank = new BrokenBank(MainframeFile.accounts(Files.readAllBytes(folder.resolve("master.dat"))));
        Arrays.stream(args).skip(2).map(Swap::valueOf).forEach(bank.swaps::add);
        for (int night = 1; night <= Integer.parseInt(args[1]); night++) {
            bank.runNight(Rules.fromCard(Files.readString(folder.resolve("card-" + night + ".dat"))),
                    MainframeFile.transactions(Files.readAllBytes(folder.resolve("tran-" + night + ".dat"))));
            Files.write(folder.resolve("java-" + night + ".csv"), Paper.table(bank).getBytes(StandardCharsets.ISO_8859_1));
            Files.write(folder.resolve("java-" + night + ".rpt"), Paper.report(bank).getBytes(StandardCharsets.ISO_8859_1));
        }
    }
}
