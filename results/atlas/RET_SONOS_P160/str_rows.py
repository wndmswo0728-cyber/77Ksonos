import sys, glob, os, numpy as np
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
def prof(S, x0=1.5):
    C, N, ix = S
    rows = {}
    for (c, r), v in N.items():
        if r == 4 and abs(C[c][0] - x0) < 1e-6:   # nitride region 4 (check)
            rows[round(C[c][1], 6)] = (v[ix[169]], v[ix[168]], v[ix[106]])
    return sorted(rows.items())
for kind in ('PGM', 'RETEN'):
    for T in (300, 77):
        out = {}
        for d in (str(T), f'P160_{T}'):
            p = glob.glob(os.path.join(B, d, f'*_{kind}_nt_*.str'))[0]
            S = load_str(p)
            out[d] = prof(S)
        print(f'== {kind} {T} K   y(um)  nt 64bit   nt P160   (pt 64/P160)')
        for (y, a), (y2, b) in zip(out[str(T)], out[f'P160_{T}']):
            print(f'  {y:9.5f} {a[0]:10.3e} {b[0]:10.3e}   {a[1]:8.1e} {b[1]:8.1e}')
