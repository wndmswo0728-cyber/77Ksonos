import sys, glob, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
B = sys.argv[1]
def load_str(p):
    C, N, codes = {}, {}, None
    for l in open(p, errors='ignore'):
        t = l[:2]
        if t == 'c ':
            a = l.split(); C[int(a[1])] = (float(a[2]), float(a[3]))
        elif t == 's ':
            codes = [int(x) for x in l.split()[2:]]
        elif t == 'n ':
            a = l.split(); v = np.array([float(x) for x in a[3:]]); N[(int(a[1]) + 1, int(round(v[0])))] = v
    return C, N, {c: i for i, c in enumerate(codes)}
def rows(S, code):
    C, N, ix = S
    r = {round(C[c][1], 6): v[ix[code]] for (c, g), v in N.items() if g == 4 and abs(C[c][0] - 1.5) < 1e-6}
    return np.array(sorted(r)), np.array([r[k] for k in sorted(r)])
for d in ('P160_300', 'P160_77', '300', '77'):
    out = {}
    for kind in ('PGM', 'RETEN'):
        S = load_str(glob.glob(os.path.join(B, d, f'*_{kind}_nt_*.str'))[0])
        y, nt = rows(S, 169); _, E = rows(S, 103)
        w = np.zeros_like(y); w[1:-1] = (y[2:] - y[:-2]) / 2; w[0] = (y[1] - y[0]) / 2; w[-1] = (y[-1] - y[-2]) / 2
        out[kind] = (nt * w * 1e3, E)
    p, r = out['PGM'][0], out['RETEN'][0]
    print(f'{d:9s} top row PGM {p[0]:.3f} -> RET {r[0]:.3f} | interior PGM {p[1:].sum():.3f} -> RET {r[1:].sum():.3f} (kept {r[1:].sum()/p[1:].sum():.3f}) | total kept {r.sum()/p.sum():.3f} | top share of RET {r[0]/r.sum():.2f}  [1e19 cm-3 x nm]')
    print(f'          |E| nitride PGM (V/cm) {np.array2string(out["PGM"][1], precision=2)}')
