import sys, glob, numpy as np
D, R = sys.argv[1], sys.argv[2]
def rd(p):
    A = np.array([[float(x) for x in l.split()[1:]] for l in open(p, errors='ignore') if l.startswith('d ')])
    return A
def vt(A):
    vg, idd, q = A[:, 0], np.abs(A[:, 8]), A[:, 12]
    lg = np.log10(idd + 1e-45)
    v9 = np.interp(-9, lg, vg) if np.all(np.diff(lg[(idd > 1e-12) & (idd < 1e-6)]) > 0) else np.nan
    v7 = np.interp(-7, lg, vg)
    gm = np.gradient(idd, vg); k = np.argmax(gm)
    vgm = vg[k] - idd[k] / gm[k]
    return v9, v7, vgm, gm[k], q.min(), q.max(), vg.min(), vg.max(), len(vg)
for t in ('300', '77'):
    for st in ('initial', 'PGM', 'ERS'):
        b = glob.glob(f'{D}/{t}/BTEST_SONOS_{st}_*.log')[0]
        v4 = glob.glob(f'{D}/{t}/SONOS_{st}_*.log')[0]
        ref = f'{R}/V3_{t}K_SONOS_static/STATIC_SONOS_{st}_temp_{t}.log'
        out = []
        for name, p in (('BTEST', b), ('V3ref', ref), ('V4', v4)):
            A = rd(p); r = vt(A); out.append((name, A, r))
            print(f'{t:>3}K {st:7s} {name:5s} VT1e-9 {r[0]:.4f} VT1e-7 {r[1]:.4f} VTgm {r[2]:.4f} gm {r[3]:.4e} netQ {r[4]:.5e}..{r[5]:.5e} Vg {r[6]:g}..{r[7]:g} n={r[8]}')
        A, B = out[0][1], out[1][1]
        if len(A) == len(B) and np.allclose(A[:, 0], B[:, 0]):
            ia, ib = np.abs(A[:, 8]), np.abs(B[:, 8]); m = ib > 1e-12
            print(f'      BTEST vs V3ref: same Vg points; max |Id ratio - 1| (Id>1e-12 A) = {np.max(np.abs(ia[m]/ib[m]-1)):.2e}')
        else:
            print('      Vg grids differ', len(A), len(B))
