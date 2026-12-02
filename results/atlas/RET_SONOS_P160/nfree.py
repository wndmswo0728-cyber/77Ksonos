import sys, glob, os, numpy as np
B = sys.argv[1]
q, kB, eps0 = 1.602176634e-19, 8.617333e-5, 8.8541878e-12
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
for d, T in (('P160_300', 300), ('P160_77', 77)):
    for kind in ('PGM', 'RETEN'):
        S = load_str(glob.glob(os.path.join(B, d, f'*_{kind}_nt_*.str'))[0]); C, N, ix = S
        r = sorted([(C[c][1], v) for (c, g), v in N.items() if g == 4 and abs(C[c][0] - 1.5) < 1e-6], key=lambda z: z[0])
        print(f'== {d} {kind}: y, nt, n_free, |E| MV/cm, PF rate 1e13*exp(-(1.2-dphi)/kT) /s')
        for y, v in r:
            F = v[ix[103]]
            epf = 1e13 * np.exp(-(1.2 - np.sqrt(q * F * 100 / (np.pi * 7.5 * eps0))) / (kB * T))
            print(f'   {y:9.5f} {v[ix[169]]:9.2e} {v[ix[106]]:9.2e} {F/1e6:6.3f} {epf:9.2e}')
