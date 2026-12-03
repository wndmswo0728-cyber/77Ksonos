"""Charge balance per decade of the PFK retention runs: dQ vs time integrals of the logged tunnel-oxide (2279) and blocking (2280)
electron currents, tunnel hole current (2281), terminal sum (20-23). python3 -I balance.py <folder with <DEV>/<T>/> [DEV ...]"""
import sys, glob, os, numpy as np
B = sys.argv[1]; DEVS = sys.argv[2:] or ['TANOS', 'TANS']
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
for dev in DEVS:
    for T in (300, 77):
        c, A = log(glob.glob(os.path.join(B, dev, str(T), '*_TRNS_Retention_nt_*.log'))[0])
        t = A[:, 0]; Q = A[:, c.index(3000)]
        I = {k: A[:, c.index(k)] for k in (2279, 2280, 2281, 2282)}
        term = [A[:, c.index(k)] for k in (20, 21, 22, 23)]
        print(f'== {dev} {T} K: decade  dQ(C/um)  int(tunnel e)  int(block e)  int(tun h)  ratio (tun e + blk e)/dQ  int(terminal sum)')
        edges = [1e-6, 1e-3, 1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 3e8]
        for a, b in zip(edges[:-1], edges[1:]):
            m = (t >= a * (1 - 1e-9)) & (t <= b * (1 + 1e-9))
            if m.sum() < 2: continue
            tt = t[m]; dQ = Q[m][-1] - Q[m][0]
            it = {kk: np.trapezoid(v[m], tt) for kk, v in I.items()}
            its = sum(np.trapezoid(v[m], tt) for v in term)
            r = (it[2279] + it[2280]) / dQ if dQ != 0 else np.nan
            print(f'   {a:7.0e}-{b:7.0e} {dQ:+.3e} {it[2279]:+.3e} {it[2280]:+.3e} {it[2281]:+.2e}  {r:7.3f}   {its:+.2e}  n={m.sum()}')
