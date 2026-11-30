import sys, glob; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
S = sys.argv[1]; D = S + '/up_pf8/PF8/'
for run in ('ON_dt1n', 'ON_dt1n_FD', 'OFF_dt1n'):
  for lab in ('250ns', '500ns', '1us'):
    f = glob.glob(D + f'DIAG_PF8_TANOS_PGM{lab}_{run}_nt*.str')
    codes, A = load(f[0]); ix = {c: 3 + i for i, c in enumerate(codes)}
    xs = np.unique(A[:, 0]); x0 = xs[np.argmin(np.abs(xs - 1.5))]
    C = A[A[:, 0] == x0]; C = C[np.argsort(C[:, 1])]
    print(f'#### {run} {lab}  x={x0:.3f}  columns: y region | nt pt | n p | |E| MV/cm | Ec Ev')
    for r in C:
        reg = int(r[ix[513]]); y = r[1]
        if y < -0.0135 or y > 0.0005: continue
        print(f' {y:9.5f} {reg} | {r[ix[169]]:9.3e} {r[ix[168]]:9.3e} | {r[ix[106]]:9.2e} {r[ix[107]]:9.2e} | {r[ix[103]]/1e6:6.2f} | {r[ix[114]]:7.3f} {r[ix[113]]:7.3f}')
