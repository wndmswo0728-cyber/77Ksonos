import sys, glob, os, numpy as np
q, kB, eps0, kBJ, m0 = 1.602176634e-19, 8.617333e-5, 8.8541878e-12, 1.380649e-23, 9.1093837e-31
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
T, sig, Nt = 300, 1e-14, 5e19
vth = np.sqrt(3 * kBJ * T / m0) * 100
for p in sys.argv[1:]:
    C, N, ix = load_str(p)
    r = sorted([(C[c][1], v) for (c, g), v in N.items() if g == 4 and abs(C[c][0] - 1.5) < 1e-6], key=lambda z: z[0])
    tag = os.path.basename(p).split('_nt_')[0]
    es = []
    for y, v in r:
        nt, n, F = v[ix[169]], v[ix[106]], v[ix[103]]
        e = sig * vth * n * (Nt - nt) / nt if nt > 0 else np.nan
        epf = 1e13 * np.exp(-(1.2 - np.sqrt(q * F * 100 / (np.pi * 7.5 * eps0))) / (kB * T))
        es.append((y, nt, n, F / 1e6, e, epf))
    print(f'== {tag}   rows: y | nt | n | F MV/cm | e_implied | e_PF')
    for y, nt, n, F, e, epf in es:
        print(f'   {y:9.5f} {nt:9.2e} {n:9.2e} {F:6.3f} {e:9.2e} {epf:9.2e}')
