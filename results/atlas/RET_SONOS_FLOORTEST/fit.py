# fit 832_i = k * a_i - e * nt_i  (a_i = sigma * v_mine * n_i * (Nt - nt_i)), interior rows, per file
import sys, glob; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
kBJ, m0 = 1.380649e-23, 9.1093837e-31
sig, Nt = 1e-14, 5e19
for f in sys.argv[2:]:
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    B = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; B = B[np.argsort(B[:, 1])]
    T = B[0, ix[124]]; v = np.sqrt(3 * kBJ * T / m0) * 100
    nt, n, r = B[:, ix[169]], B[:, ix[106]], B[:, ix[832]]
    a = sig * v * n * (Nt - nt)
    m = (nt > 1e17)   # rows with substantial trapped charge
    M = np.vstack([a[m], -nt[m]]).T
    (k, e), res, *_ = np.linalg.lstsq(M, r[m], rcond=None)
    pred = M @ np.array([k, e])
    print(f'{f.split("/")[-1][:40]:40s} T {T:.0f}: rows {m.sum()}  k (ATLAS sigma*v / mine) {k:.3f}   e {e:.4e} /s   max rel misfit {np.max(np.abs(pred - r[m]) / np.abs(a[m]*k)):.1e}')
    print('     per-row e with this k:', ' '.join(f'{(k*a[i]-r[i])/nt[i]:.4e}' for i in np.where(m)[0]))
