import sys, glob, os, numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nfree.py')).read().split('for d, T in')[0])
kBJ, m0 = 1.380649e-23, 9.1093837e-31
sig, Nt = 1e-14, 5e19
print('implied emission e = sigma*v_th*n*(Nt-nt)/nt (1/s), v_th = sqrt(3kT/m0); PF = 1e13*exp(-(1.2-dphi)/kT)')
for d, T in (('300', 300), ('P160_300', 300), ('77', 77), ('P160_77', 77)):
    S = load_str(glob.glob(os.path.join(B, d, '*_RETEN_nt_*.str'))[0]); C, N, ix = S
    r = sorted([(C[c][1], v) for (c, g), v in N.items() if g == 4 and abs(C[c][0] - 1.5) < 1e-6], key=lambda z: z[0])
    vth = np.sqrt(3 * kBJ * T / m0) * 100
    out = []
    for y, v in r:
        nt, n, F = v[ix[169]], v[ix[106]], v[ix[103]]
        e = sig * vth * n * (Nt - nt) / nt
        epf = 1e13 * np.exp(-(1.2 - np.sqrt(q * F * 100 / (np.pi * 7.5 * eps0))) / (kB * T))
        out.append(f'{e:.1e}/{epf:.0e}')
    print(f'{d:9s}', '  '.join(out))
