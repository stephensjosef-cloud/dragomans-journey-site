#!/bin/bash
# Runs a month through the ordinary COBOL programs: cobol.sh FOLDER NIGHTS [WORK FOLDER]. The work folder is build.sh's.
set -e; at=${3:-/tmp/move-the-bank}; cd "$1"; cp master.dat OLDMAST.DAT
for ((n=1; n<=$2; n++)); do
  cp "tran-$n.dat" TRANIN.DAT; cp "card-$n.dat" CARD.DAT
  for p in NB010 NB020 NB030 NB040; do "$at/$p" > /dev/null; done
  cp NEWMAST.DAT "cobol-$n.dat"; cp REPORT.DAT "cobol-$n.rpt"; mv NEWMAST.DAT OLDMAST.DAT
done
