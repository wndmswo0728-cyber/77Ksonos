import sys; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
for f in sys.argv[2:]:
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    B = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; B = B[np.argsort(B[:, 1])]
    Ec = B[:, ix[114]]
    print(f'{f.split("/")[-1][:28]} T {B[0, ix[124]]:.0f}: Ec - Ec(blocking edge) meV, blocking -> tunnel side:', ' '.join(f'{(v-Ec[0])*1e3:6.1f}' for v in Ec), f'| |E| MV/cm {np.median(B[:, ix[103]])/1e6:.3f}')
