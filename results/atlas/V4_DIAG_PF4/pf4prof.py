import sys, glob; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
S = sys.argv[1]
q = 1.602176634e-19
src = {'PFon': S + '/up_pf2/300/DIAG_HF_TANOS_{t}_PFon_*.str', 'noEmit': S + '/up_pf2/300/DIAG_HF_TANOS_{t}_noEmit_*.str',
       'B1': S + '/up_pf4/DIAG_HF4_TANOS_{t}_B1_*.str', 'B3': S + '/up_pf4/DIAG_HF4_TANOS_{t}_B3_*.str'}
for t in ('10us', '1ms', '10ms'):
    print(f'################ {t}  (x = 1.5 um, nitride rows; nt cm^-3, n cm^-3, Jn_y A/cm2, 832/830 cm^-3/s, |E| MV/cm)')
    P = {}
    for tag, pat in src.items():
        codes, A = load(glob.glob(pat.format(t=t))[0]); ix = {c: 3 + i for i, c in enumerate(codes)}
        xs = np.unique(A[:, 0]); x0 = xs[np.argmin(np.abs(xs - 1.5))]
        B = A[(A[:, 0] == x0) & (A[:, ix[513]] == 4)]; B = B[np.argsort(B[:, 1])]
        P[tag] = B, ix
    y = P['PFon'][0][:, 1]
    print(' y(um)   ' + ''.join(f'| nt {k:7s}' for k in P) + ''.join(f'| 832 {k:6s}' for k in P) + ''.join(f'| n {k:6s}' for k in P) + '| E(B3)')
    for i in range(len(y)):
        s = f'{y[i]:9.5f} '
        s += ''.join(f'| {P[k][0][i, P[k][1][169]]:9.3e} ' for k in P)
        s += ''.join(f'| {P[k][0][i, P[k][1][832]]:+9.2e} ' for k in P)
        s += ''.join(f'| {P[k][0][i, P[k][1][106]]:8.1e} ' for k in P)
        s += f'| {P["B3"][0][i, P["B3"][1][103]]/1e6:5.2f}'
        print(s)
    for k in P:
        B, ix = P[k]; yy = B[:, 1] * 1e-4
        print(f'   {k:7s} int nt dy = {np.trapezoid(B[:, ix[169]], yy):.4e} cm^-2   int 832 dy = {np.trapezoid(B[:, ix[832]], yy):+.3e} cm^-2/s'
              f'   int 830 dy = {np.trapezoid(B[:, ix[830]], yy):+.3e}   top/bottom Jn_y {B[0, ix[224]]:+.2e} {B[-1, ix[224]]:+.2e}')
