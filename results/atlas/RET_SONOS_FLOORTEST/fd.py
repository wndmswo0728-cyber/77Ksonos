# quasi-equilibrium check: ln(nt/(Nt-nt)) + Ec/kT along the nitride (constant = flat trap Fermi level)
import sys; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
kB = 8.617333e-5; Nt = 5e19
for f in sys.argv[2:]:
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    B = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; B = B[np.argsort(B[:, 1])]
    T = B[0, ix[124]]; kT = kB * T
    nt = B[:, ix[169]]; Ec = B[:, ix[114]]
    Ef_t = Ec + kT * np.log(nt / (Nt - nt))   # trap-occupancy Fermi level relative to Ec - Et (same Et everywhere)
    print(f'T {T:.0f}: Ec - Ec(blocking edge) meV: ' + ' '.join(f'{(v-Ec[0])*1e3:6.1f}' for v in Ec))
    print(f'         trap Fermi level (Ec + kT ln(nt/(Nt-nt))) rel. to blocking edge, meV: ' + ' '.join(f'{(v-Ef_t[0])*1e3:6.1f}' for v in Ef_t))
