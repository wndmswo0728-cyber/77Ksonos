"""Balance per time window with the end-of-step current (backward Euler) vs e*dt (e = representative row emission: 300 K 5e-5 /s,
77 K floor 1e-13 /s). python3 -I steps.py <folder with <DEV>/<T>/>"""
import sys, glob, os, numpy as np
B = sys.argv[1]
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
E = {300: 5e-5, 77: 1e-13}   # representative row emission /s (rows.py: 300 K 7e-7..7e-5, 77 K floor)
for dev in ('TANOS', 'SONOS', 'TANS'):
    for T in (300, 77):
        c, L = log(glob.glob(os.path.join(B, dev, str(T), '*_TRNS_Retention_nt_*.log'))[0])
        t = L[:, 0]; Q = L[:, c.index(3000)]; I = L[:, c.index(2279)]
        print(f'== {dev} {T} K: t_end-of-group  dt/t  e*dt  ratio sum(I dt)/dQ over group')
        for a, b in [(1e1, 1e2), (1e2, 1e3), (1e3, 3e3), (3e3, 1e4), (1e4, 3e4), (3e4, 1e5), (1e5, 1e6), (1e6, 1e7), (1e7, 3e8)]:
            m = np.where((t > a) & (t <= b))[0]
            if len(m) < 1: continue
            dt = t[m] - t[m - 1]; dQ = Q[m[-1]] - Q[m[0] - 1]; It = np.sum(I[m] * dt)   # backward Euler: end-of-step current
            print(f'   {a:6.0e}-{b:6.0e}  dt/t {np.median(dt / t[m]):.2f}  e*dt {E[T] * np.median(dt):9.2e}  ratio {-It / dQ:8.3f}')
