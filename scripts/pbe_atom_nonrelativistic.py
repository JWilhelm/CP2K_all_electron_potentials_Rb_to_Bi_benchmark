"""Free atom, PBE, non-relativistic, point nucleus, spherically averaged ground-state occupation of the new
all-electron entry (electrons per l from data/ALL_POTENTIALS), in one basis set of a CP2K basis file.
Prints one JSON line with the total energy.
Usage: pbe_atom_nonrelativistic.py <element> <CP2K basis file> <basis set name> <ALL_POTENTIALS file>"""
import json
import re
import sys
import numpy as np
from pyscf import gto, dft
from free_atom_basis import basis_from_cp2k_file

element, basis_file, basis_name, potential_file = sys.argv[1:5]
entry = re.search(rf"^{element} +ALLELECTRON ALL\n(.*)\n", open(potential_file).read(), re.M)
electrons_per_l = [int(n) for n in entry.group(1).split()]
lmax_occupied = len(electrons_per_l) - 1
mol = gto.M(atom=[[element, (0, 0, 0)]], basis={element: basis_from_cp2k_file(basis_file, basis_name, element)},
            spin=sum(electrons_per_l) % 2, verbose=0)
mol.spin = 0  # spherical fractional occupation below, also for an odd number of electrons
ao_l = np.array(["spdfghik".index(x[2][-1]) for x in mol.ao_labels(fmt=False)])
mf = dft.RKS(mol)
mf.xc = "pbe"; mf.grids.level = 5; mf.conv_tol = 1e-9; mf.max_cycle = 300


def spherical_occupation(mo_energy=None, mo_coeff=None):
    """electrons of each l filled into the lowest orbitals of that l, the same fraction for all m of a shell"""
    mo_l = np.argmax([np.sum(mo_coeff[ao_l == l] ** 2, axis=0) for l in range(lmax_occupied + 1)], axis=0)
    occ = np.zeros(len(mo_energy))
    for l in range(lmax_occupied + 1):
        capacity = 2 * (2 * l + 1)
        for k, i in enumerate(np.argsort(np.where(mo_l == l, mo_energy, np.inf))[:np.count_nonzero(mo_l == l)]):
            occ[i] = np.clip(electrons_per_l[l] - (k // (2 * l + 1)) * capacity, 0, capacity) / (2 * l + 1)
    return occ


mf.get_occ = spherical_occupation
mf.kernel()
print(json.dumps({"element": element, "basis": basis_name, "electrons_per_l": electrons_per_l,
                  "energy_hartree": mf.e_tot, "converged": bool(mf.converged)}))
