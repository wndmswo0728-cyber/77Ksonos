"""VT (1e-9 A and 1e-7 A), max gm, SS, netcharge of the 2nd-go reads (initial / PGM / RETEN) of the PFK runs, all devices.
python3 -I reads.py <folder with <DEV>/<T>/ PFK run outputs>"""
import sys, glob, os, numpy as np
B = sys.argv[1]
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
def vt_at(vg, idr, I):
    lg = np.log10(np.clip(idr, 1e-300, None)); L = np.log10(I)
    k = np.where((lg[:-1] < L) & (lg[1:] >= L))[0]
    if not len(k): return np.nan
    k = k[0]
    return vg[k] + (L - lg[k]) / (lg[k + 1] - lg[k]) * (vg[k + 1] - vg[k])
VT = {}
for dev in ('SONOS', 'TANOS', 'TANS'):
    for T in (300, 77):
        for kind in ('initial', 'PGM', 'RETEN'):
            c, A = log(glob.glob(os.path.join(B, dev, str(T), f'*_{kind}_nt_*.log'))[0])
            vg = A[:, c.index(2)]; idr = np.abs(A[:, c.index(22)]); q = A[:, c.index(3000)]
            v9, v11, v7 = (vt_at(vg, idr, I) for I in (1e-9, 1e-11, 1e-7))
            gm = np.gradient(idr, vg)
            ss = 1000 * (v9 - v11) / 2 if np.isfinite(v11) else np.nan
            VT[(dev, T, kind)] = v9
            print(f'{dev:5s} {T:3d} {kind:7s} VT(1e-9) {v9:7.4f} VT(1e-7) {v7:7.4f} SS {ss:5.1f} gmmax {gm.max():.4e} at {vg[np.argmax(gm)]:5.2f} V '
                  f'Idmin {idr.min():.1e} Id(end) {idr[-1]:.2e} Q {q[0]:.6e}..{q[-1]:.6e} Vg {vg[0]:g}->{vg[-1]:g} n {len(vg)}')
for dev in ('SONOS', 'TANOS', 'TANS'):
    for T in (300, 77):
        i, p, r = (VT[(dev, T, k)] for k in ('initial', 'PGM', 'RETEN'))
        print(f'{dev:5s} {T:3d} dVT_PGM {p - i:.4f}  dVT_3e8s {r - i:.4f}  kept {(r - i) / (p - i) * 100:.1f} %  MW-like VT_RET-VT_init')
