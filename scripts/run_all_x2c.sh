#!/bin/bash
# Runs all free-atom inputs on an idle login node (n2login1): 12 at a time, 4 OpenMP threads each (48 of 128 cores), nice 10.
cd "$(dirname "$0")"
module --force purge; module load DefaultModules; module load toolchain; module load foss/2025b
M=/path/to/cp2k/exe  # folder of the CP2K binary
export LD_LIBRARY_PATH=$M:$LD_LIBRARY_PATH OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
ls -d *_rloc_*/ | sed 's#/##' | xargs -P 12 -I{} bash -c "cd {} && nice -n 10 $M/cp2k.psmp -i atom.inp -o atom.out > atom.log 2>&1"
echo ALL_DONE > done.txt
