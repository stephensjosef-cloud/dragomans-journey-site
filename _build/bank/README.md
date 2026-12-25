# Move the bank

A made-up bank's nights, run on two computers in the visitor's browser: real COBOL compiled to WebAssembly, and a new Java system compiled to JavaScript. After each night the Proof Machine's engine compares every field of all 8,412 accounts. The page is https://dragomansjourney.com/move-the-bank.html.

- `cobol/`: four programs (sort, post, interest, report) and their copybooks. `night.c` runs them in order.
- `java/bank/`: the new system. `Bank.java` is the bank; `BrokenBank.java` holds the six mistakes a visitor can switch on.
- `world.js` makes the customers and each day's business from one seed, `worker.js` runs a night, `page.html` is the page (words, look, script).
- `compiled/` is what `build.sh` makes: `cobol.js` and `cobol.wasm` (the COBOL), `bank.js` (the Java).
- `licenses.txt` goes out as `/move-the-bank-licenses.txt`. The page links it.
- The comparing is done by `../proof/engine/proof.js`, the Proof Machine's own file. There is no second copy.

`../tools/bank.py` puts it together and `../final.py` adds the site's bar and menu. A change to the page's words or look needs only the site build. A change to the COBOL or the Java needs `build.sh` first.

## Building the COBOL and the Java

`./build.sh` needs GnuCOBOL 3.1.2 (`apt-get install gnucobol3` on Ubuntu 24.04), Emscripten 7.0.5 (emsdk), JDK 21 or later, TeaVM 0.14.1's jars, and two libraries built with Emscripten from unchanged source:

    GMP 6.3.0      https://gmplib.org/download/gmp/gmp-6.3.0.tar.xz
      emconfigure ./configure --host=none --disable-assembly --disable-shared --enable-static --prefix=$WASM_GMP CFLAGS=-O2
      emmake make install
      (Ubuntu's copy of the source has no doc/ folder: make doc/Makefile.in with an empty "all install clean check" rule first)

    GnuCOBOL 3.1.2 https://archive.ubuntu.com/ubuntu/pool/universe/g/gnucobol3/gnucobol3_3.1.2.orig.tar.xz
      sha256 597005d71fd7d65b90cbe42bbfecd5a9ec0445388639404662e70d53ddf22574
      emconfigure ./configure --host=wasm32-unknown-emscripten --without-db --with-curses=no --disable-nls --without-xml2
        --without-cjson --disable-shared --enable-static CPPFLAGS=-I$WASM_GMP/include LDFLAGS=-L$WASM_GMP/lib CFLAGS=-O2
      emmake make -C libcob

    WASM_GMP    GMP's --prefix folder
    WASM_COBOL  the GnuCOBOL source folder after that make
    TEAVM       a folder with teavm-jso-0.14.1.jar, and teavm-cli 0.14.1 with everything it needs in d/lib/

To use your own version of GMP or GnuCOBOL's library, build it the same way, point those names at it and run `./build.sh`. The same source makes the same `cobol.js` and `bank.js`, byte for byte, and a `cobol.wasm` that differs only in the time of the build.

## Checks

From `tests/`, with a folder for the month's files:

    node month.js DIR                                     the page's own month, 85,662 transactions
    ./cobol.sh DIR 31                                     the ordinary COBOL programs run it
    java -cp /tmp/move-the-bank/classes bank.Main DIR 31  the ordinary Java runs it and compares
    node web.js DIR 31                                    the browser builds against the ordinary ones
    node swaps.js DIR                                     what each planted mistake does, night by night
    node wild.js 278 11                                   awkward made-up nights: huge balances, half cents, bad transactions

The page: `NODE_PATH=$(npm root -g) node tools/test_bank.mjs` from `_build/`, and `node bank/tests/safari.js` for Safari's engine on Linux.

## Limits

No IBM mainframe has run it. The files are plain text (ASCII), not a mainframe's EBCDIC.
