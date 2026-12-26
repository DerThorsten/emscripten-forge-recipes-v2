#!/bin/bash
set -euxo pipefail

# libcohomcalg.a contains the cohomCalg program itself (main.o), so linking
# it gives the command line tool
em++ -o cohomcalg.js -L${PREFIX}/lib -lcohomcalg -sALLOW_MEMORY_GROWTH -sNODERAWFS

node cohomcalg.js --integrated tests/CP2.in | tee out.txt

# integrated mode prints the cohomology dimensions per line bundle
grep -E "0, *0, *1" out.txt
grep -E "6, *0, *0" out.txt

# threads flavor: the two line bundles are counted at the same time. A thread
# that cannot be started is not an error for cohomCalg (it goes on with those
# it got), so this checks the result, not that a second thread ran.
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    node cohomcalg.js --integrated --threads=2 tests/CP2.in | tee out_threads.txt
    grep -E "0, *0, *1" out_threads.txt
    grep -E "6, *0, *0" out_threads.txt
fi
