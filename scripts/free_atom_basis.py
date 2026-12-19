"""Basis set of one element from a CP2K basis file as a PySCF basis (one PySCF shell per CP2K set and l)."""
import numpy as np


def basis_from_cp2k_file(file_name, name, element):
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
