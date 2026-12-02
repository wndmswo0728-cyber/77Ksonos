import sys, glob, os, numpy as np
sys.path.insert(0, sys.argv[2]); from strlib import load
B = sys.argv[1]
def rows(f, x0=1.5):
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    Bm = A[(np.abs(A[:, 0] - x0) < 1e-9) & (A[:, ix[513]] == 4)]; Bm = Bm[np.argsort(Bm[:, 1])]
    return Bm, ix
R = {}
for n, g in (('1', 'PFtau'), ('2', 'PF'), ('3', 'noPF')):
    for k in ('PGM', 'RET1ms', 'RET1s'):
        R[g, k] = rows(glob.glob(os.path.join(B, n, f'*_{k}_nt_*.str'))[0])
# identical files?
for k in ('RET1ms', 'RET1s'):
    a, b = R['PFtau', k][0], R['PF', k][0]
    print(k, 'PFtau vs PF max rel diff over all nitride rows/fields:', np.nanmax(np.abs(a - b) / (np.abs(a) + 1e-300)))
print('row y | nt(1ms) PF | nt(1s)-nt(1ms) PF | same noPF | diff PF-noPF | 832 PF (1ms, 1s) | n PF/noPF')
for i in range(len(R['PF', 'RET1s'][0])):
    a0, ix = R['PF', 'RET1ms']; a1, _ = R['PF', 'RET1s']; b0, _ = R['noPF', 'RET1ms']; b1, _ = R['noPF', 'RET1s']
    dP = a1[i, ix[169]] - a0[i, ix[169]]; dN = b1[i, ix[169]] - b0[i, ix[169]]
    print(f'{a0[i,1]:9.5f} {a0[i,ix[169]]:.6e} {dP:+.4e} {dN:+.4e} {dP-dN:+.4e}  {a0[i,ix[832]]:+.3e} {a1[i,ix[832]]:+.3e}  {a1[i,ix[106]]/b1[i,ix[106]]:.4e}')
# PGM state identical?
a, b = R['PF', 'PGM'][0], R['noPF', 'PGM'][0]
print('PGM PF vs noPF max rel diff:', np.nanmax(np.abs(a - b) / (np.abs(a) + 1e-300)))
# PF - noPF change 1 ms -> 1 s, integrated over y (trapezoid, cm^-2)
a0, ix = R['PF', 'RET1ms']; a1, _ = R['PF', 'RET1s']; b0, _ = R['noPF', 'RET1ms']; b1, _ = R['noPF', 'RET1s']
d = (a1[:, ix[169]] - a0[:, ix[169]]) - (b1[:, ix[169]] - b0[:, ix[169]])
yy = a0[:, 1] * 1e-4
w = np.zeros(len(yy)); w[:-1] += np.diff(yy) / 2; w[1:] += np.diff(yy) / 2
print('row weights (nm):', ' '.join(f'{x*1e7:.3f}' for x in w))
print(f'PF-noPF extra change: top row {d[0]*w[0]:+.3e} cm^-2, rows 2-6 {np.sum(d[1:6]*w[1:6]):+.3e}, bottom {d[6]*w[6]:+.3e}, total {np.sum(d*w):+.3e}')
print('net loss rate per interior row (PF, 1 ms -> 1 s) /s:', ' '.join(f'{-(a1[i,ix[169]]-a0[i,ix[169]])/a0[i,ix[169]]/1.0:.2e}' for i in range(1, 6)))
