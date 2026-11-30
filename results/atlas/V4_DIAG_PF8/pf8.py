import sys, glob; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
S = sys.argv[1]; D = S + '/up_pf8/PF8/'
q = 1.602176634e-19
rd = lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p, errors='ignore') if l.startswith('d ')])
def integ(A, ix, c):
    N = A[A[:, ix[513]] == 4]; xs = np.unique(N[:, 0]); ys = np.unique(N[:, 1])
    G = np.zeros((len(ys), len(xs)))
    for r in N: G[np.searchsorted(ys, r[1]), np.searchsorted(xs, r[0])] = r[ix[c]]
    return np.trapezoid(np.trapezoid(G, ys * 1e-4, axis=0), xs * 1e-4) * q * 1e-4
runs = {'ON_dt1n': 'ON_dt1n_nt', 'OFF_dt1n': 'OFF_dt1n_nt', 'ON_dt100p': 'ON_dt100p_nt', 'ON_dt1n_FD': 'ON_dt1n_FD_nt'}
times = {'250ns': 2.5e-7, '500ns': 5e-7, '1us': 1e-6, '2us': 2e-6}
print('run         t      | netcharge(log)  q*int nt   q*int pt   free n    free p   | injected(TR)  injected(BE)  blocking out | e-books: (trapped e + free n) / (injected - blocking)')
res = {}
for k, pat in runs.items():
    L = rd(glob.glob(D + f'DIAG_PF8_TANOS_PGM_{pat}*.log')[0]); t = L[:, 0]
    for lab, tt in times.items():
        f = glob.glob(D + f'DIAG_PF8_TANOS_PGM{lab}_{pat}*.str')
        if not f: continue
        codes, A = load(f[0]); ix = {c: 3 + i for i, c in enumerate(codes)}
        ne, nh, fn, fp = (integ(A, ix, c) for c in (169, 168, 106, 107))
        m = t <= tt * 1.000001; B = L[m]; d = np.diff(B[:, 0])
        tr = np.sum(0.5 * (B[1:, 15] + B[:-1, 15]) * d); be = np.sum(B[1:, 15] * d); bl = np.sum(0.5 * (B[1:, 16] + B[:-1, 16]) * d)
        res[(k, lab)] = (B[-1, 19], ne, nh, tr, bl)
        print(f'{k:11s} {lab:6s} | {B[-1,19]:.5e}  {ne:.4e} {nh:.3e} {fn:.2e} {fp:.2e} | {tr:.4e}  {be:.4e}  {bl:.3e}  | {(ne+fn)/(tr-bl):.4f}')
