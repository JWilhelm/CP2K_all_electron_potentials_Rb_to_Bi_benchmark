"""Free-atom GAPW inputs (PBE, spin-free X2C, point nucleus) for every new all-electron entry, with r_loc 0.4, 0.5, 0.6
(only r_loc changes), to compare with the PySCF energies in x2c/pyscf_reference/. Run from the top folder of this repository with the
file data/ALL_POTENTIALS of CP2K (after the pull request) copied to ./ALL_POTENTIALS; writes x2c/<El>_rloc_<r>/atom.inp.
The non-relativistic inputs in nonrelativistic/ are the same without the section &RELATIVISTIC."""
import os
import re

ELEMENTS = "Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi".split()
FAMILIES = ["aug-DZVP-MOLOPT-GTH-tier-2", "aug-DZVP-MOLOPT-GTH-tier-1", "aug-SZV-MOLOPT-GTH-tier-2",
            "aug-SZV-MOLOPT-GTH-tier-1"]
basis_text = open("x2c/BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED").read()
pot = open("ALL_POTENTIALS").read()
for r in ("0.4", "0.5", "0.6"):
    open(f"x2c/ALL_POTENTIALS_rloc_{r}", "w").write(pot.replace("     0.50000000    0", f"     {float(r):.8f}    0"))
TEMPLATE = """&GLOBAL
  PROJECT atom
  PRINT_LEVEL LOW
  RUN_TYPE ENERGY
&END GLOBAL
&FORCE_EVAL
  METHOD QS
  &DFT
    BASIS_SET_FILE_NAME ../BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED
    POTENTIAL_FILE_NAME ../ALL_POTENTIALS_rloc_{r}
    &POISSON
      PERIODIC NONE
      POISSON_SOLVER MT
    &END POISSON
    &MGRID
      CUTOFF 500
      REL_CUTOFF 100
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-12
      METHOD GAPW
    &END QS
    &SCF
      ADDED_MOS 30
      CHOLESKY OFF
      EPS_EIGVAL 1.0E-7
      EPS_SCF 1.0E-7
      MAX_SCF 300
      SCF_GUESS ATOMIC
      &MIXING
        ALPHA 0.2
        BETA 0.5
        GMIX_P T
        NBROYDEN 8
        METHOD BROYDEN_MIXING
      &END MIXING
      &SMEAR ON
        ELECTRONIC_TEMPERATURE [K] 1000
        METHOD FERMI_DIRAC
      &END SMEAR
    &END SCF
    &RELATIVISTIC
      METHOD X2C
    &END RELATIVISTIC
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  &SUBSYS
    &CELL
      ABC 12.0 12.0 12.0
      PERIODIC NONE
    &END CELL
    &COORD
      {e} 6.0 6.0 6.0
    &END COORD
    &KIND {e}
      BASIS_SET {basis}
      POTENTIAL ALL
    &END KIND
  &END SUBSYS
&END FORCE_EVAL
"""
for e in ELEMENTS:
    fam = next(f for f in FAMILIES if re.search(rf"^{e} {f}-core-valence-separated-20$", basis_text, re.M))
    for r in ("0.4", "0.5", "0.6"):
        d = f"x2c/{e}_rloc_{r}"
        os.makedirs(d, exist_ok=True)
        open(f"{d}/atom.inp", "w").write(TEMPLATE.format(e=e, r=r, basis=f"{fam}-core-valence-separated-20"))
    print(e, fam)
