import sys, glob, os, numpy as np
U, DTT, PFK = sys.argv[1], sys.argv[2], sys.argv[3]   # BDF upload folder, DTT log, PFK results folder
Q0 = -9.909049e-15
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    L = np.array(rows)
    return L[:, 0], L[:, cols.index(3000)], L[:, cols.index(2279)]
R = {}
for n in (20, 80):
    R[f'BDF{n}'] = log((glob.glob(os.path.join(U, f'TANOS_RET_BDF{n}_TRNS_Retention_nt_*.log')) + glob.glob(os.path.join(U, f'TANOS_RET_BDF{n}_TRNS_Retention_300K.log')))[0])
R['DTT'] = log(DTT)
R['PFK300'] = log(os.path.join(PFK, 'TANOS_RET_PFK_TRNS_Retention_300K.log'))
R['PFK77'] = log(os.path.join(PFK, 'TANOS_RET_PFK_TRNS_Retention_77K.log'))
ts = [1e-6, 1e-3, 1, 100, 1e3, 3e3, 1e4, 3e4, 1e5, 1e6, 1e7, 1e8, 3e8]
print('Q/Q0       ' + ''.join(f'{x:>8.0e}' for x in ts))
for k, (t, Q, _) in R.items():
    print(f'{k:10s} ' + ''.join(f'{np.interp(np.log(x), np.log(t), Q) / Q0:8.4f}' if t[0] <= x <= t[-1] * 1.0001 else f'{"-":>8s}' for x in ts))
print('balance (end-of-step 2279 x dt / dQ) and (trapezoid)')
edges = [1e-6, 1e-3, 1, 1e2, 1e3, 3e3, 1e4, 3e4, 1e5, 1e6, 1e7, 1e8, 3e8]
print('window          ' + '  '.join(f'{k:>16s}' for k in R))
for a, b in zip(edges[:-1], edges[1:]):
    s = []
    for k, (t, Q, I) in R.items():
        m = np.where((t > a * (1 + 1e-9)) & (t <= b * (1 + 1e-9)))[0]
        if len(m) == 0 or t[-1] < b * 0.999: s.append(f'{"-":>16s}'); continue
        dt = t[m] - t[m - 1]; dQ = Q[m[-1]] - Q[m[0] - 1]
        e = -np.sum(I[m] * dt) / dQ; tr = -np.sum(0.5 * (I[m] + I[m - 1]) * dt) / dQ
        s.append(f'{e:7.3f} {tr:7.3f} ')
    print(f'{a:6.0e}-{b:6.0e}  ' + '  '.join(s))
