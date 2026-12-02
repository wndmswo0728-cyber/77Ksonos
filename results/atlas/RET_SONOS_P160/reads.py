import sys, glob, os, numpy as np
B = sys.argv[1]
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
c0 = None
for T in (300, 77):
    for kind in ('initial', 'PGM', 'RETEN'):
        line = []
        for d in (str(T), f'P160_{T}'):
            p = glob.glob(os.path.join(B, d, f'*_{kind}_nt_*.log'))[0]
            c, A = log(p)
            if c0 is None: print('cols', c); c0 = c
            vg = A[:, c.index(2)]; idr = np.abs(A[:, c.index(23) if 23 in c else 8])
            # drain current: electrode 3 (drain) current code 22? find by name order cgate source drain substrate -> currents 20..23
            idr = np.abs(A[:, c.index(22)])
            q = A[:, c.index(3000)] if 3000 in c else np.full(len(vg), np.nan)
            m = vg >= vg[0] - 1e-9
            lg = np.log10(np.clip(idr, 1e-300, None))
            k = np.where((lg[:-1] < -9) & (lg[1:] >= -9))[0]
            vt = vg[k[0]] + (-9 - lg[k[0]]) / (lg[k[0] + 1] - lg[k[0]]) * (vg[k[0] + 1] - vg[k[0]]) if len(k) else np.nan
            gm = np.gradient(idr, vg); 
            # floor: min |Id| in the sweep
            line.append(f'{d:9s} VT {vt:7.4f}  gmmax {gm.max():.3e}  Idmin {idr.min():.1e}  Q {q[0]:.5e}..{q[-1]:.5e}  n {len(vg)} Vg {vg[0]:g}->{vg[-1]:g}')
        print(f'{T} {kind}'); [print('   ', l) for l in line]
