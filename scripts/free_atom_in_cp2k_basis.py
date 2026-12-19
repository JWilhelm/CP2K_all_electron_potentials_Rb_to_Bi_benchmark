"""Free atom, PBE, spin-free X2C with a point nucleus (as CP2K), spherically averaged ground-state occupation, in one
basis set of a CP2K basis file, or in the uncontracted dyall-v4z primitives (reference).
Prints one JSON line: energy, energies of the occupied orbitals (one per n, l), number of functions, smallest
eigenvalue of the overlap matrix of the normalised functions, convergence.
Usage: free_atom_in_cp2k_basis.py <element> reference
       free_atom_in_cp2k_basis.py <element> <CP2K basis file> <basis set name> [core-with-dyall-v4z-below-20]"""
import json
import sys
import numpy as np
from pyscf import gto
from pbe_x2c_atom import pbe_x2c_atom

hartree_in_eV = 27.211386
element = sys.argv[1]


def basis_from_cp2k_file(file_name, name):
    """PySCF basis of the set <name> of <element>: one PySCF shell per CP2K set and l"""
    lines = [x.split("#")[0].split() for x in open(file_name)]
    lines = [x for x in lines if x]
    i = next(k for k, x in enumerate(lines) if len(x) >= 2 and x[0].lower() == element.lower() and name in x[1:])
    n_set, i, basis = int(lines[i + 1][0]), i + 2, []
    for _ in range(n_set):
        _, lmin, lmax, n_prim = [int(x) for x in lines[i][:4]]
        n_contracted = [int(x) for x in lines[i][4:]]
        block = np.array([[float(y.replace("D", "E")) for y in x] for x in lines[i + 1:i + 1 + n_prim]])
        column = 1
        for l, n in zip(range(lmin, lmax + 1), n_contracted):
            basis.append([l] + [[row[0]] + list(row[column:column + n]) for row in block])
            column += n
        i += 1 + n_prim
    return basis


if sys.argv[2] == "reference":
    basis = [[shell[0], [shell[1][0], 1.0]] for shell in gto.uncontract(gto.load("dyall-v4z", element))]
else:
    basis = basis_from_cp2k_file(sys.argv[2], sys.argv[3])
if len(sys.argv) > 4:  # test of the core functions alone: valence sets replaced by the dyall-v4z primitives <= 20
    basis = [s for s in basis if min(row[0] for row in s[1:]) > 20.0] + [
        [shell[0], [shell[1][0], 1.0]] for shell in gto.uncontract(gto.load("dyall-v4z", element)) if shell[1][0] <= 20.0]
mf, ao_l, occ, smallest_overlap_eigenvalue = pbe_x2c_atom(element, basis)
lmax = int(ao_l.max())
mo_l = np.argmax([np.sum(mf.mo_coeff[ao_l == l] ** 2, axis=0) for l in range(lmax + 1)], axis=0)
orbital_energies = {"spdfghik"[l]: [float(e) * hartree_in_eV for e in
                                    np.sort(mf.mo_energy[(occ > 0) & (mo_l == l)]).reshape(-1, 2 * l + 1).mean(axis=1)]
                    for l in range(lmax + 1) if np.any((occ > 0) & (mo_l == l))}
print(json.dumps({"element": element, "basis": sys.argv[2:], "energy_eV": mf.e_tot * hartree_in_eV,
                  "converged": bool(mf.converged), "functions": int(mf.mol.nao),
                  "smallest_overlap_eigenvalue": smallest_overlap_eigenvalue, "orbital_energies_eV": orbital_energies}))
