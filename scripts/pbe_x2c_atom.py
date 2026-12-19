"""Free atom, PBE, spin-free X2C with a point nucleus (as CP2K), spherically averaged ground-state occupation.
The X2C core Hamiltonian is built in the canonically orthonormalised primitives (overlap eigenvalues above 1e-9):
PySCF's own sfx2c1e works in the raw primitives and loses eV for heavy atoms when they are nearly dependent
(Ba in the dyall-v3z primitives: 15.8 eV above the reference; 0056: As 1.486 and 1.4859 bohr^-2)."""
import numpy as np
from pyscf import gto, dft, lib
from pyscf.data import elements
from pyscf.x2c import x2c, sfx2c1e


def pbe_x2c_atom(element, basis):
    """converged RKS object, angular momentum of every AO, occupation numbers, smallest overlap eigenvalue of the
    normalised functions"""
    electrons_per_l = elements.CONFIGURATION[elements.charge(element)]
    lmax_occupied = max(l for l, n in enumerate(electrons_per_l) if n > 0)
    mol = gto.M(atom=[[element, (0, 0, 0)]], basis={element: basis}, spin=elements.charge(element) % 2, verbose=0)
    mol.spin = 0  # spherical fractional occupation below, also for an odd number of electrons
    ao_l = np.array(["spdfghik".index(x[2][-1]) for x in mol.ao_labels(fmt=False)])

    overlap_ao = mol.intor_symmetric("int1e_ovlp")
    norm = 1 / np.sqrt(np.diag(overlap_ao))
    smallest_overlap_eigenvalue = float(np.linalg.eigvalsh(overlap_ao * np.outer(norm, norm))[0])

    primitive_mol, contraction = sfx2c1e.SpinFreeX2CHelper(mol).get_xmol(mol)
    overlap = primitive_mol.intor_symmetric("int1e_ovlp")
    eigenvalue, eigenvector = np.linalg.eigh(overlap)
    orthonormal = eigenvector[:, eigenvalue > 1e-9] / np.sqrt(eigenvalue[eigenvalue > 1e-9])
    kinetic, nuclear, p_nuclear_p = (orthonormal.T @ primitive_mol.intor_symmetric(name) @ orthonormal
                                     for name in ("int1e_kin", "int1e_nuc", "int1e_pnucp"))
    x2c_core = x2c._x2c1e_get_hcore(kinetic, nuclear, p_nuclear_p, np.eye(orthonormal.shape[1]), lib.param.LIGHT_SPEED)
    to_contracted = contraction.T @ overlap @ orthonormal
    x2c_core = to_contracted @ x2c_core @ to_contracted.T

    mf = dft.RKS(mol)
    mf.get_hcore = lambda *args: x2c_core
    mf.xc = "pbe"; mf.grids.level = 5; mf.conv_tol = 1e-9; mf.max_cycle = 150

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
    return mf, ao_l, mf.get_occ(mf.mo_energy, mf.mo_coeff), smallest_overlap_eigenvalue
