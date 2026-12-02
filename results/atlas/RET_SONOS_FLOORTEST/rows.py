import sys, glob, os, numpy as np
sys.path.insert(0, sys.argv[2]); from strlib import load
B = sys.argv[1]
q, kB, eps0, kBJ, m0 = 1.602176634e-19, 8.617333e-5, 8.8541878e-12, 1.380649e-23, 9.1093837e-31
T, sig, Nt = 77, 1e-14, 5e19
def rows(f, x0=1.5):
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    Bm = A[(np.abs(A[:, 0] - x0) < 1e-9) & (A[:, ix[513]] == 4)]; Bm = Bm[np.argsort(Bm[:, 1])]
    return Bm, ix
for kind in ('RET1ms', 'RET1s'):
    R = {}
    for n, g in (('1', 'PFtau'), ('2', 'PF'), ('3', 'noPF')):
        R[g] = rows(glob.glob(os.path.join(B, n, f'*_{kind}_nt_*.str'))[0])
    Bn, ix = R['noPF']
    C = sig * Bn[:, ix[106]] * (Nt - Bn[:, ix[169]])
    m = C > 0
    v = Bn[m, ix[832]] / C[m]
    print(f'##### {kind}: noPF v = 832/(sigma n (Nt-nt)) per row (cm/s):', ' '.join(f'{x:.3e}' for x in v))
    for g, (Bm, ix) in R.items():
        print(f'== {g} {kind}: y | nt | n | p | F MV/cm | 830 | 831 | 832 | 833 | e_impl = C/nt with v from noPF median')
        vv = np.median(v) if len(v) else np.nan
        for r in Bm:
            nt, n, F = r[ix[169]], r[ix[106]], r[ix[103]]
            Cg = sig * vv * n * (Nt - nt)
            e = Cg / nt if nt > 0 else np.nan
            print(f'  {r[1]:9.5f} {nt:9.3e} {n:9.2e} {r[ix[107]]:9.2e} {F/1e6:6.3f} {r[ix[830]]:+9.2e} {r[ix[831]]:+9.2e} {r[ix[832]]:+9.2e} {r[ix[833]]:+9.2e} {e:9.2e}')
        yy = Bm[:, 1] * 1e-4
        print(f'   int nt dy {np.trapezoid(Bm[:, ix[169]], yy):.5e} cm^-2   int n dy {np.trapezoid(Bm[:, ix[106]], yy):.3e}')
