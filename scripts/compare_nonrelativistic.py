"""Table of the non-relativistic free-atom energies (PBE, GAPW) with the new all-electron entries of data/ALL_POTENTIALS:
CP2K with r_loc 0.4, 0.5, 0.6 bohr against PySCF (point nucleus, same basis set and electrons per l).
Run from the top folder of this repository. Input: nonrelativistic/<El>_rloc_<r>/atom.out.gz, nonrelativistic/pyscf_<El>.json. Output: table_of_all_elements_nonrelativistic.md."""
import gzip
import json
import re
from pathlib import Path

potentials = Path("nonrelativistic/ALL_POTENTIALS_rloc_0.5").read_text()
order = re.findall(r"^(\w+) +ALLELECTRON", potentials, re.M)
conf = dict(re.findall(r"^(\w+) +ALLELECTRON ALL\n(.*)\n", potentials, re.M))
rows = ["| element | electrons s p d f | CP2K E (Ha), r_loc 0.5 | PySCF − CP2K (mHa) | E(0.4) − E(0.5) (mHa) "
        "| E(0.6) − E(0.5) (mHa) | SCF steps |", "|---|---|---|---|---|---|---|"]
not_converged = []
for e in order[order.index("Rb"):]:
    energy, steps = {}, {}
    for r in ("0.4", "0.5", "0.6"):
        text = gzip.open(f"nonrelativistic/{e}_rloc_{r}/atom.out.gz", "rt").read()
        m = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
        if not m or "SCF run converged" not in text:
            not_converged.append(f"CP2K {e} r_loc {r}")
            continue
        energy[r], steps[r] = float(m[-1]), int(re.findall(r"SCF run converged in +(\d+) steps", text)[-1])
    pyscf = json.loads(Path(f"nonrelativistic/pyscf_{e}.json").read_text())
    if not pyscf["converged"]:
        not_converged.append(f"PySCF {e}")
    if len(energy) < 3:
        continue
    rows.append(f"| {e} | {' '.join(conf[e].split())} | {energy['0.5']:.6f} | "
                f"{(pyscf['energy_hartree'] - energy['0.5']) * 1e3:.2f} | {(energy['0.4'] - energy['0.5']) * 1e3:.3f} | "
                f"{(energy['0.6'] - energy['0.5']) * 1e3:.3f} | {steps['0.4']}/{steps['0.5']}/{steps['0.6']} |")
text = "\n".join(rows) + "\n\nNot converged: " + (", ".join(not_converged) or "none") + "\n"
Path("table_of_all_elements_nonrelativistic.md").write_text(text)
print(text)
