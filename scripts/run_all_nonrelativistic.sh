#!/bin/bash
# Non-relativistic free atoms: 96 CP2K runs (12 at a time x 4 OpenMP threads) and 32 PySCF references (8 at a time,
# 1 thread) on one node, nice 10.
cd "$(dirname "$0")/../nonrelativistic"
module --force purge; module load DefaultModules; module load toolchain; module load foss/2025b
M=/path/to/cp2k/exe  # folder of the CP2K binary
( . /path/to/venv_with_pyscf/bin/activate
  for d in $(ls -d *_rloc_0.5/ | tr -d /); do e=${d%_rloc_0.5}; b=$(grep -A1 "&KIND $e" $d/atom.inp | awk '/BASIS_SET/{print $2}'); echo "$e $b"; done |
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 xargs -P 8 -L 1 bash -c 'nice -n 10 python ../scripts/pbe_atom_nonrelativistic.py $0 BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED $1 ALL_POTENTIALS_rloc_0.5 > pyscf_$0.json 2> pyscf_$0.err' ) &
export LD_LIBRARY_PATH=$M:$LD_LIBRARY_PATH OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
ls -d *_rloc_*/ | sed 's#/##' | xargs -P 12 -I{} bash -c "cd {} && nice -n 10 $M/cp2k.psmp -i atom.inp -o atom.out > atom.log 2>&1"
wait
echo ALL_DONE > done.txt
