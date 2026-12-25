#!/bin/bash
# Compiles the COBOL for the browser (GnuCOBOL's runtime and GMP, built by Emscripten) and the Java (TeaVM) into compiled/.
#   ./build.sh [WORK FOLDER]     the ordinary COBOL programs and Java classes stay in the work folder, for the tests
# Needs cobc 3.1.2 and emcc 7.0.5 on the PATH, JDK 21 or later, and WASM_COBOL, WASM_GMP and TEAVM. README.md says how to make each.
set -e; cd "$(dirname "$0")"; here=$PWD; work=${1:-/tmp/move-the-bank}; mkdir -p "$work/classes" compiled
for p in NB010 NB020 NB030 NB040; do
  cobc -x -std=ibm -I cobol -o "$work/$p" "cobol/$p.cbl" 2>/dev/null
  cobc -C -std=ibm -I cobol -o "$work/$p.c" "cobol/$p.cbl"
done
(cd "$work" && emcc -O2 -Wno-deprecated-non-prototype "$here/cobol/night.c" NB0?0.c -I. -I"$WASM_COBOL" -I"$WASM_GMP/include" \
  "$WASM_COBOL/libcob/.libs/libcob.a" "$WASM_GMP/lib/libgmp.a" -sALLOW_MEMORY_GROWTH -sEXIT_RUNTIME=1 -sFORCE_FILESYSTEM \
  -sMODULARIZE -sEXPORT_NAME=CobolNight -sINVOKE_RUN=0 -sEXPORTED_RUNTIME_METHODS=FS,callMain -sENVIRONMENT=web,node -o cobol.js)
javac --release 21 -cp "$TEAVM/teavm-jso-0.14.1.jar" -d "$work/classes" java/bank/*.java 2>/dev/null
java -cp "$TEAVM/d/lib/*" org.teavm.cli.TeaVMRunner -t js -m -O 2 --js-module-type umd -p "$work/classes" $(ls "$TEAVM"/d/lib/*.jar | sed "s/^/-p /") -d "$work" -f bank.js bank.Web 2>&1 | grep -v Picked
cp "$work/cobol.js" "$work/cobol.wasm" "$work/bank.js" compiled/; ls -la compiled
