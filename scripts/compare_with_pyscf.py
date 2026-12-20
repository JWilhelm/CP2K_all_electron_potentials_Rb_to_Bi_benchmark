"""Table of the free-atom energies (PBE, spin-free X2C, GAPW) with the new all-electron entries of data/ALL_POTENTIALS:
CP2K with r_loc 0.4, 0.5, 0.6 bohr against PySCF (point nucleus, same basis set, x2c/pyscf_reference/).
Run from the top folder of this repository. Input: x2c/<El>_rloc_<r>/atom.out.gz, x2c/pyscf_reference/<El>.json. Output: table_of_all_elements.md."""
import gzip
import json
import re
from pathlib import Path

hartree_in_eV = 27.211386
order = re.findall(r"^(\w+) +ALLELECTRON", Path("x2c/ALL_POTENTIALS_rloc_0.5").read_text(), re.M)
elements = [e for e in order[order.index("Rb"):]]
rows = ["| element | electrons s p d f | CP2K E (Ha), r_loc 0.5 | PySCF − CP2K (mHa) | E(0.4) − E(0.5) (mHa) "
        "| E(0.6) − E(0.5) (mHa) | SCF steps |", "|---|---|---|---|---|---|---|"]
conf = dict(re.findall(r"^(\w+) +ALLELECTRON ALL\n(.*)\n", Path("x2c/ALL_POTENTIALS_rloc_0.5").read_text(), re.M))
not_converged = []
for e in elements:
    energy, steps = {}, {}
    for r in ("0.4", "0.5", "0.6"):
        out = Path(f"x2c/{e}_rloc_{r}/atom.out.gz")
        text = gzip.open(out, "rt").read() if out.exists() else ""
        m = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
        if not m or "SCF run converged" not in text:
            not_converged.append(f"{e} r_loc {r}")
            continue
        energy[r], steps[r] = float(m[-1]), int(re.findall(r"SCF run converged in +(\d+) steps", text)[-1])
    pyscf = json.loads(Path(f"x2c/pyscf_reference/{e}.json").read_text())["energy_eV"] / hartree_in_eV
    if len(energy) < 3:
        continue
    rows.append(f"| {e} | {' '.join(conf[e].split())} | {energy['0.5']:.6f} | {(pyscf - energy['0.5']) * 1e3:.2f} | "
                f"{(energy['0.4'] - energy['0.5']) * 1e3:.3f} | {(energy['0.6'] - energy['0.5']) * 1e3:.3f} | "
                f"{steps['0.4']}/{steps['0.5']}/{steps['0.6']} |")
Path("table_of_all_elements.md").write_text("\n".join(rows) + "\n\nNot converged: " + (", ".join(not_converged) or "none") + "\n")
print("\n".join(rows)); print("Not converged:", not_converged or "none")
