"""Trap rates (SONOS.RATES 830 trap<->electrode tunnelling, 832 trap<->CB) integrated over the nitride at x = 1.5 um in the 3e8 s .str vs the
logged dQ/dt of the last step and the logged tunnel current. python3 -I rates.py <folder with <DEV>/<T>/> ../RET_SONOS_FLOORTEST"""
import sys, glob, os, numpy as np
B = sys.argv[1]; sys.path.insert(0, sys.argv[2])
from strlib import load
q = 1.602176634e-19
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
for dev in ('SONOS', 'TANOS', 'TANS'):
    for T in (300, 77):
        d = os.path.join(B, dev, str(T))
        codes, A = load(glob.glob(os.path.join(d, '*_RETEN_nt_*.str'))[0]); ix = {c: 3 + i for i, c in enumerate(codes)}
        if 830 not in ix: print(dev, T, 'no rates'); continue
        R = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; R = R[np.argsort(R[:, 1])]
        y = R[:, 1] * 1e-4; w = np.zeros(len(R)); w[:-1] += np.diff(y) / 2; w[1:] += np.diff(y) / 2
        conv = q * 1e-4 * 1e-4   # cm^-2 s^-1 -> A/um (Lg 1 um, per um depth, uniform in x)
        s = {c: np.sum(R[:, ix[c]] * w) * conv for c in (830, 831, 832, 833)}
        c, L = log(glob.glob(os.path.join(d, '*_TRNS_Retention_nt_*.log'))[0])
        t = L[:, 0]; Q = L[:, c.index(3000)]; I = L[:, c.index(2279)]
        dqdt = (Q[-1] - Q[-2]) / (t[-1] - t[-2])
        print(f'{dev:5s} {T:3d} int830 {s[830]:+.3e} int831 {s[831]:+.2e} int832 {s[832]:+.3e} int833 {s[833]:+.2e} A/um | '
              f'log end: dQ/dt {dqdt:+.3e} 2279 {I[-1]:+.3e} ratio {I[-1]/dqdt if dqdt else np.nan:8.2f}')
        print('   rows 830:', ' '.join(f'{x:+.1e}' for x in R[:, ix[830]]))
        print('   rows 832:', ' '.join(f'{x:+.1e}' for x in R[:, ix[832]]))
