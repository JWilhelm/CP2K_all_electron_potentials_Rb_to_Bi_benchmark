# All-electron potentials for Rb to Bi in CP2K: free-atom benchmark

This repository contains all inputs, outputs and scripts of the tests for the CP2K pull request "Add all-electron potentials for Rb to Bi" ([cp2k/cp2k](https://github.com/cp2k/cp2k)).

## What the pull request adds

CP2K reads the all-electron "potential" of an element (`POTENTIAL ALL` in `&KIND`) from `data/ALL_POTENTIALS`, which is also part of `data/POTENTIAL`. An entry has three lines, for example

```
Sr ALLELECTRON ALL
   10   18   10
     0.50000000    0
```

The second line is the number of electrons of the free atom for each angular momentum (s, p, d and, where occupied, f). The third line starts with the radius r_loc (in bohr) of the Gaussian nuclear charge. CP2K takes the sum of the electron numbers as the nuclear charge and uses the numbers for the atomic start guess. All-electron GAPW calculations need such an entry.

Before the pull request, `data/ALL_POTENTIALS` had entries for H to Kr and for I. The pull request adds 31 entries: Rb, Sr, Y, Zr, Nb, Mo, Tc, Ru, Rh, Pd, Ag, Cd, In, Sn, Sb, Te, Xe, Cs, Ba, Hf, Ta, W, Re, Os, Ir, Pt, Au, Hg, Tl, Pb, Bi. The lanthanides La to Lu and the elements beyond Bi are not added. The I entry is unchanged and only moved, so that all entries are ordered by nuclear charge.

- The electron numbers are those of the ground-state configuration of the free atom (e.g. Nb 4d⁴ 5s¹, Pd 4d¹⁰ 5s⁰, Ag 4d¹⁰ 5s¹, Pt 5d⁹ 6s¹). The existing entries of Cr and Cu are not changed.
- r_loc = 0.5 bohr for all new entries, as in the existing entries of Br, Kr and I.
- For all 68 entries of the file the sum of the electron numbers equals the nuclear charge Z.

`scripts/new_entries.py` writes the entries into `data/ALL_POTENTIALS`.

## Test

Free atom of each of the 32 elements from Rb to Bi that have an entry after the pull request (the 31 new ones and I), each with r_loc = 0.4, 0.5 and 0.6 bohr (only r_loc differs between the three runs): 96 CP2K runs without relativistic corrections (`nonrelativistic/`) and the same 96 runs with spin-free X2C (`x2c/`).

Settings of the CP2K runs (`<El>_rloc_<r>/atom.inp`):

- PBE, all-electron GAPW, `CUTOFF 500`, `REL_CUTOFF 100`, `EPS_DEFAULT 1.0E-12`
- one atom in a non-periodic cubic cell of 12 Å (`PERIODIC NONE`, `POISSON_SOLVER MT`)
- Fermi-Dirac smearing with an electronic temperature of 1000 K, `ADDED_MOS 30`
- diagonalisation with Broyden mixing (`ALPHA 0.2`, `BETA 0.5`, `NBROYDEN 8`, `GMIX_P T`), `EPS_SCF 1.0E-7`, `MAX_SCF 300`, `SCF_GUESS ATOMIC`
- basis sets from the file `BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED`: all-electron basis sets with core functions (exponents above 20 bohr⁻²) from the occupied orbitals of the free atom plus the augmented MOLOPT valence functions. The basis set is `aug-DZVP-MOLOPT-GTH-tier-2-core-valence-separated-20` for 31 elements and `aug-SZV-MOLOPT-GTH-tier-1-core-valence-separated-20` for Os.
- the X2C inputs differ only by `&RELATIVISTIC METHOD X2C`
- CP2K 2026.2 development version, 1 MPI rank with 4 OpenMP threads

Reference: PySCF with the same basis set, PBE, a point nucleus, the same number of electrons for each angular momentum as in the entry, and a spherically averaged occupation (the electrons of one angular momentum are spread evenly over all its magnetic quantum numbers). The spin-free X2C reference also uses a point nucleus.

What the test can show: only the nuclear charge of an entry enters the energy of a converged calculation. An electron number that is wrong by one changes the nuclear charge and with it the total energy by hundreds of hartree, so agreement with PySCF within millihartree (mHa) confirms the electron numbers. The runs with r_loc = 0.4 and 0.6 bohr show how much the energy depends on the choice r_loc = 0.5 bohr.

## Results without relativistic corrections

All 96 CP2K runs and all 32 PySCF runs converge. The column "SCF steps" gives the number of SCF steps for r_loc = 0.4 / 0.5 / 0.6 bohr.

| element | electrons s p d f | CP2K E (Ha), r_loc 0.5 | PySCF − CP2K (mHa) | E(0.4) − E(0.5) (mHa) | E(0.6) − E(0.5) (mHa) | SCF steps |
|---|---|---|---|---|---|---|
| Rb | 9 18 10 | -2931.429160 | 4.18 | -0.007 | 0.009 | 17/17/17 |
| Sr | 10 18 10 | -3123.502389 | -0.28 | 0.015 | 0.035 | 34/32/33 |
| Y | 10 18 11 | -3322.561605 | 9.93 | 0.004 | -0.003 | 24/24/24 |
| Zr | 10 18 12 | -3528.610476 | 16.07 | -0.000 | -0.000 | 31/31/31 |
| Nb | 9 18 14 | -3741.660602 | 29.31 | 0.024 | -0.010 | 31/28/28 |
| Mo | 9 18 15 | -3961.369866 | 27.08 | 0.023 | -0.018 | 30/30/30 |
| Tc | 10 18 15 | -4190.707127 | 92.33 | 0.029 | -0.018 | 41/45/44 |
| Ru | 9 18 17 | -4425.824081 | 50.39 | 0.002 | -0.002 | 35/35/35 |
| Rh | 9 18 18 | -4668.597733 | 61.96 | -0.020 | 0.014 | 36/36/36 |
| Pd | 8 18 20 | -4917.504294 | -0.44 | -0.053 | 0.039 | 30/30/30 |
| Ag | 9 18 20 | -5175.153970 | 4.63 | -0.062 | 0.043 | 23/23/23 |
| Cd | 10 18 20 | -5440.940741 | 0.55 | -0.034 | 0.025 | 25/26/27 |
| In | 10 19 20 | -5715.922914 | 9.90 | 0.063 | -0.039 | 31/31/31 |
| Sn | 10 20 20 | -5997.011707 | 14.20 | 0.140 | -0.090 | 22/22/22 |
| Sb | 10 21 20 | -6285.184153 | 15.85 | 0.250 | -0.003 | 26/26/30 |
| Te | 10 22 20 | -6581.973311 | 14.37 | 0.286 | -0.174 | 29/30/30 |
| I | 10 23 20 | -6879.990237 | 8.22 | 0.091 | -0.069 | 24/24/24 |
| Xe | 10 24 20 | -7197.428587 | -0.90 | 0.197 | -0.137 | 27/27/27 |
| Cs | 11 24 20 | -7516.978580 | 0.44 | -0.300 | 0.197 | 32/35/35 |
| Ba | 12 24 20 | -7837.968605 | -7.81 | -1.124 | 0.717 | 35/35/35 |
| Hf | 12 24 22 14 | -14108.613463 | 28.96 | 1.182 | -0.783 | 40/42/43 |
| Ta | 12 24 23 14 | -14573.669988 | 50.65 | 0.753 | -0.505 | 38/38/38 |
| W | 12 24 24 14 | -15032.874333 | 95.71 | 0.535 | -0.363 | 44/44/42 |
| Re | 12 24 25 14 | -15512.290218 | 153.02 | 0.198 | -0.132 | 45/44/44 |
| Os | 12 24 26 14 | -16038.862452 | 200.44 | -0.013 | 0.037 | 45/44/44 |
| Ir | 12 24 27 14 | -16492.921037 | 259.41 | -0.731 | 0.488 | 42/42/42 |
| Pt | 11 24 29 14 | -16996.552901 | 128.74 | -0.894 | 0.634 | 46/46/47 |
| Au | 11 24 30 14 | -17433.349939 | -4.71 | -0.990 | 0.664 | 28/28/29 |
| Hg | 12 24 30 14 | -17953.648123 | -8.86 | -0.899 | 0.601 | 30/30/30 |
| Tl | 12 25 30 14 | -18485.023064 | 6.53 | 0.378 | -0.252 | 29/29/29 |
| Pb | 12 26 30 14 | -19028.692159 | 8.62 | 0.441 | -0.298 | 39/39/39 |
| Bi | 12 27 30 14 | -19564.558562 | 8.71 | 0.255 | -0.176 | 32/32/32 |

- Atoms whose occupied orbitals are all completely filled (Sr, Pd, Cd, Xe, Ba, Hg) agree with PySCF within 0.3 to 9 mHa (Sr −0.28, Pd −0.44, Cd 0.55, Xe −0.90, Ba −7.81, Hg −8.86 mHa).
- Atoms with partly filled orbitals differ by up to 259 mHa (Ir), always with the lower energy in CP2K. In CP2K the Fermi-Dirac smearing is free to choose the occupation with the lowest energy, while PySCF keeps the fixed spherically averaged ground-state configuration. This difference comes from the occupation and not from the entries.
- Changing r_loc from 0.5 to 0.4 or 0.6 bohr changes the energy by at most 1.2 mHa (Hf).

## Results with spin-free X2C

With the input above (Broyden `ALPHA 0.2`, 1000 K, `MAX_SCF 300`) 74 of the 96 CP2K runs converge. For 24 of the 32 elements all three runs converge; these are in the table. All 32 PySCF references converge.

| element | electrons s p d f | CP2K E (Ha), r_loc 0.5 | PySCF − CP2K (mHa) | E(0.4) − E(0.5) (mHa) | E(0.6) − E(0.5) (mHa) | SCF steps |
|---|---|---|---|---|---|---|
| Rb | 9 18 10 | -2980.686737 | 3.83 | 0.012 | -0.008 | 25/25/25 |
| Sr | 10 18 10 | -3178.940547 | -0.71 | 0.012 | -0.008 | 30/30/30 |
| Y | 10 18 11 | -3384.611145 | 9.69 | 0.005 | -0.003 | 30/30/30 |
| Zr | 10 18 12 | -3597.919370 | 15.62 | -0.001 | 0.000 | 33/33/33 |
| Nb | 9 18 14 | -3818.982249 | 42.26 | 0.017 | -0.011 | 35/35/35 |
| Mo | 9 18 15 | -4047.942698 | 28.70 | 0.026 | -0.017 | 37/37/37 |
| Tc | 10 18 15 | -4284.911152 | 58.31 | 0.021 | -0.014 | 44/44/44 |
| Ru | 9 18 17 | -4530.012445 | 33.17 | 0.006 | -0.003 | 54/53/56 |
| Rh | 9 18 18 | -4783.348679 | 39.22 | -0.026 | 0.013 | 52/57/57 |
| Pd | 8 18 20 | -5045.055028 | 0.45 | -0.039 | 0.026 | 43/43/43 |
| Ag | 9 18 20 | -5315.173632 | 4.87 | -0.044 | 0.029 | 32/32/32 |
| Cd | 10 18 20 | -5593.764521 | 0.64 | -0.014 | 0.006 | 33/33/33 |
| In | 10 19 20 | -5880.734682 | 8.84 | 0.044 | -0.047 | 30/30/30 |
| Sn | 10 20 20 | -6176.290213 | 13.61 | 0.156 | -0.104 | 28/28/28 |
| Sb | 10 21 20 | -6480.531308 | 14.41 | 0.118 | -0.079 | 36/36/36 |
| Te | 10 22 20 | -6793.557754 | 12.63 | 0.126 | -0.085 | 62/61/61 |
| I | 10 23 20 | -7115.473533 | 7.20 | 0.134 | -0.094 | 38/38/38 |
| Xe | 10 24 20 | -7446.382510 | -2.26 | 0.129 | -0.087 | 42/42/42 |
| Cs | 11 24 20 | -7786.030979 | 0.80 | -0.236 | 0.156 | 56/53/47 |
| Hf | 12 24 22 14 | -15080.653815 | 21.53 | 0.798 | -0.549 | 52/52/51 |
| Au | 11 24 30 14 | -19018.714728 | -1.49 | -1.445 | 1.017 | 70/70/74 |
| Hg | 12 24 30 14 | -19630.413170 | -6.07 | -1.423 | 0.967 | 67/68/67 |
| Tl | 12 25 30 14 | -20254.616539 | 11.05 | -0.035 | 0.064 | 69/69/72 |
| Pb | 12 26 30 14 | -20891.602505 | 15.06 | -0.121 | 0.046 | 75/74/76 |

- Atoms whose occupied orbitals are all completely filled (Sr, Pd, Cd, Xe, Hg) agree with PySCF within 0.5 to 6 mHa. Atoms with partly filled orbitals differ by up to 58 mHa (Tc) for the same reason as without X2C.
- Changing r_loc from 0.5 to 0.4 or 0.6 bohr changes the energy by at most 1.4 mHa (Au).

### Elements that do not converge with X2C

The following 22 runs of 8 elements are not in the table, because the SCF did not converge:

| element | runs not converged | remark |
|---|---|---|
| Ba | r_loc 0.4, 0.5, 0.6 | not converged with `ALPHA 0.2`; converges with `ALPHA 0.1` |
| Ta | r_loc 0.4, 0.5, 0.6 | |
| W | r_loc 0.4, 0.5, 0.6 | |
| Re | r_loc 0.4, 0.5, 0.6 | |
| Os | r_loc 0.4, 0.5, 0.6 | |
| Ir | r_loc 0.6 | r_loc 0.4 and 0.5 converge (−17832.874242 and −17832.873062 Ha; PySCF − CP2K = 28.63 mHa for r_loc 0.5) |
| Pt | r_loc 0.4, 0.5, 0.6 | |
| Bi | r_loc 0.4, 0.5, 0.6 | |

### Further X2C runs with other mixing settings

`x2c/mixing_tests/<El>_<variant>/` contains further runs of these 8 elements with r_loc = 0.5 bohr and `MAX_SCF 800`. The variants are

- `alpha_0.05` and `alpha_0.1`: Broyden `ALPHA 0.05` and `ALPHA 0.1`, 1000 K
- `alpha_0.1_3000K`: `ALPHA 0.1`, electronic temperature 3000 K
- `alpha_0.1_nbroyden_4_3000K`: `ALPHA 0.1`, `NBROYDEN 4`, 3000 K
- `nonrelativistic`: the input of `nonrelativistic/` (`ALPHA 0.2`, 1000 K, no X2C) as a cross-check; the non-relativistic results of all 32 elements are those of `nonrelativistic/`

Number of SCF steps; "yes" = converged (with the total energy in Ha), "no" = not converged, "not started" = only the input is in the folder:

| element | `alpha_0.05` | `alpha_0.1` | `alpha_0.1_3000K` | `alpha_0.1_nbroyden_4_3000K` | `nonrelativistic` |
|---|---|---|---|---|---|
| Ba | 466, no | 78, yes (−8134.706292) | 89, yes (−8134.710298) | 329, no | 35, yes |
| Ta | 272, no | not started | 104, no | 152, no | 38, yes |
| W | not started | not started | not started | 32, no | not started |
| Re | 327, no | 327, no | 171, no | 199, no | 44, yes |
| Os | 477, no | 483, no | 340, no | 346, no | 44, yes |
| Ir | 337, no | 332, no | 77, yes (−17832.915660) | 144, yes (−17832.915901) | 42, yes |
| Pt | 336, no | 328, no | 198, no | 196, no | 46, yes |
| Bi | 410, no | 414, no | 270, no | 313, no | 32, yes |

None of the runs marked "no" reached 800 SCF steps. They were stopped by hand on 19 Dec 2026 at 23:12 and 23:25 (Berlin time), when it was clear that they diverge: energies far from the expected value, several total energies positive, residuals between 1 and 400. The runs marked "not started" were never run, so nothing is known from them; for W only one of the four X2C variants ran (32 steps).

Summary of the X2C runs: Ba converges with `ALPHA 0.1`, and Ir with r_loc = 0.5 bohr converges with `ALPHA 0.2` at 1000 K and with `ALPHA 0.1` at 3000 K. With Ba, the SCF with X2C converges for 25 of the 32 elements. For Ta, W, Re, Os, Pt and Bi no X2C run converged, and Ir with r_loc = 0.6 bohr was not converged either (it was run only with the first input).

Reasons:

- The entries are not the cause. The same atoms with the same entries, basis sets and SCF settings converge without X2C in 32 to 46 SCF steps (table above), and an entry enters a calculation only through the nuclear charge and the atomic start guess.
- All seven elements have partly filled orbitals (Ta, W, Re, Os, Ir, Pt: 5d; Bi: 6p). Why the SCF with X2C does not converge for them is not known yet. It is an open problem of X2C for these atoms and is investigated separately from the pull request.

No relativistic energy is therefore reported here for Ta, W, Re, Os, Pt and Bi; for Ba only from the run with `ALPHA 0.1`, and for Ir only with r_loc = 0.4 and 0.5 bohr.

## Regtest of the pull request

`regtest/` contains the regtest that the pull request adds as `tests/QS/regtest-gapw-2/Sr-all-electron.inp`, its basis set file `BASIS_ALL_ELECTRON_Sr` and its output: Sr atom in a cubic cell of 5 Å, all-electron GAPW, PBE, non-relativistic, basis set `aug-SZV-MOLOPT-ae-tier-1-CV20`, with the new Sr entry. Total energy −3123.622211478683 Ha, CP2K run time 3.5 s.

## Contents

| path | content |
|---|---|
| `nonrelativistic/<El>_rloc_<r>/` | `atom.inp` and `atom.out.gz` of the CP2K run of element `<El>` with r_loc = `<r>` bohr, without relativistic corrections |
| `nonrelativistic/pyscf_<El>.json` | PySCF reference (total energy in hartree, electrons for each angular momentum, convergence) |
| `nonrelativistic/ALL_POTENTIALS_rloc_0.4`, `_0.5`, `_0.6` | `data/ALL_POTENTIALS` of the pull request with r_loc of the heavy elements set to 0.4, 0.5 (as in the pull request) and 0.6 bohr |
| `nonrelativistic/BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED` | basis sets of all 32 elements |
| `x2c/<El>_rloc_<r>/` | the same runs with spin-free X2C |
| `x2c/mixing_tests/<El>_<variant>/` | further X2C runs with other mixing settings for the 8 elements that did not converge (r_loc = 0.5 bohr) |
| `x2c/pyscf_reference/<El>.json` | PySCF spin-free X2C reference (total energy in eV, orbital energies, convergence) |
| `x2c/BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED` | basis sets of all 32 elements |
| `regtest/` | input, basis set file and output of the new regtest |
| `scripts/` | scripts, see below |
| `table_of_all_elements_nonrelativistic.md` | table of all elements without relativistic corrections |
| `table_of_all_elements.md` | table of all elements with spin-free X2C |

## How to rerun

All commands are run from the top folder of the repository. Before use, set `M` (folder of the CP2K binary) and the path of the Python environment with PySCF in the two `run_all_*.sh` scripts.

1. Entries: `python scripts/new_entries.py <cp2k>/data/ALL_POTENTIALS` inserts the entries into the file of a CP2K source tree without them.
2. CP2K inputs: copy `data/ALL_POTENTIALS` of CP2K with the pull request to `./ALL_POTENTIALS`, then `python scripts/make_atom_inputs.py` writes `x2c/<El>_rloc_<r>/atom.inp`. The non-relativistic inputs are the same without the `&RELATIVISTIC` section.
3. CP2K runs: `scripts/run_all_x2c.sh` runs all inputs in `x2c/`, `scripts/run_all_nonrelativistic.sh` all inputs in `nonrelativistic/` (12 runs at a time with 4 OpenMP threads each). A single run: `cd nonrelativistic/Xe_rloc_0.5 && cp2k.psmp -i atom.inp -o atom.out`.
4. PySCF references without relativistic corrections: `scripts/run_all_nonrelativistic.sh` also starts them, in `nonrelativistic/`, as `python ../scripts/pbe_atom_nonrelativistic.py <El> BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED <basis set> ALL_POTENTIALS_rloc_0.5 > pyscf_<El>.json` (reads the CP2K basis set file with `scripts/free_atom_basis.py`).
5. PySCF references with spin-free X2C: `python scripts/free_atom_in_cp2k_basis.py <El> x2c/BASIS_ALL_ELECTRON_CORE_VALENCE_SEPARATED <basis set>` (uses `scripts/pbe_x2c_atom.py`).
6. Tables: `python scripts/compare_nonrelativistic.py` and `python scripts/compare_with_pyscf.py` read the gzipped CP2K outputs and the PySCF json files and write `table_of_all_elements_nonrelativistic.md` and `table_of_all_elements.md`.
