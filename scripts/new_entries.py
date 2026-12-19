"""Insert all-electron entries for Rb-Bi (elements of the core-valence separated basis sets) into data/ALL_POTENTIALS.

Electron counts per l (s, p, d, f) from the ground-state configurations of the free atoms.
r_loc 0.5 as for Kr and I.  The sum of the counts is the nuclear charge Z (CP2K sets zeff = sum).
"""
import re
import sys

Z = {"Rb": 37, "Sr": 38, "Y": 39, "Zr": 40, "Nb": 41, "Mo": 42, "Tc": 43, "Ru": 44, "Rh": 45, "Pd": 46,
     "Ag": 47, "Cd": 48, "In": 49, "Sn": 50, "Sb": 51, "Te": 52, "I": 53, "Xe": 54, "Cs": 55, "Ba": 56,
     "Hf": 72, "Ta": 73, "W": 74, "Re": 75, "Os": 76, "Ir": 77, "Pt": 78, "Au": 79, "Hg": 80, "Tl": 81,
     "Pb": 82, "Bi": 83}
# (n_s, n_p, n_d, n_f)
CONF = {"Rb": (9, 18, 10), "Sr": (10, 18, 10), "Y": (10, 18, 11), "Zr": (10, 18, 12), "Nb": (9, 18, 14),
        "Mo": (9, 18, 15), "Tc": (10, 18, 15), "Ru": (9, 18, 17), "Rh": (9, 18, 18), "Pd": (8, 18, 20),
        "Ag": (9, 18, 20), "Cd": (10, 18, 20), "In": (10, 19, 20), "Sn": (10, 20, 20), "Sb": (10, 21, 20),
        "Te": (10, 22, 20), "I": (10, 23, 20), "Xe": (10, 24, 20), "Cs": (11, 24, 20), "Ba": (12, 24, 20),
        "Hf": (12, 24, 22, 14), "Ta": (12, 24, 23, 14), "W": (12, 24, 24, 14), "Re": (12, 24, 25, 14),
        "Os": (12, 24, 26, 14), "Ir": (12, 24, 27, 14), "Pt": (11, 24, 29, 14), "Au": (11, 24, 30, 14),
        "Hg": (12, 24, 30, 14), "Tl": (12, 25, 30, 14), "Pb": (12, 26, 30, 14), "Bi": (12, 27, 30, 14)}
for e, c in CONF.items():
    assert sum(c) == Z[e], e


def entry(e, conf, rloc="0.50000000"):
    return f"{e:2s} ALLELECTRON ALL\n" + "".join(f"{n:5d}" for n in conf) + f"\n     {rloc}    0\n#\n"


fn = sys.argv[1]
text = open(fn).read()
# drop the old I entry, append Rb..Bi (incl. I, unchanged) in order of Z after Kr
old_i = "I  ALLELECTRON ALL\n   10   23   20\n     0.50000000    0\n#\n"
assert old_i in text
text = text.replace(old_i, "")
assert text.endswith("Kr ALLELECTRON ALL\n    8   18   10\n     0.50000000    0\n#\n")
text += "".join(entry(e, CONF[e]) for e in CONF)
open(fn, "w").write(text)
