import sys, glob; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
S = sys.argv[1]; kT = 8.617333e-5 * 300
src = {'PFon': S + '/up_pf2/300/DIAG_HF_TANOS_{t}_PFon_*.str', 'noEmit': S + '/up_pf2/300/DIAG_HF_TANOS_{t}_noEmit_*.str',
       'B1': S + '/up_pf4/DIAG_HF4_TANOS_{t}_B1_*.str', 'B3': S + '/up_pf4/DIAG_HF4_TANOS_{t}_B3_*.str'}
print('r = n_nitride / (n_oxide * exp((Ec_ox - Ec_nit)/kT))  at the N.I double points, x = 1.25 / 1.5 / 1.75 um')
print('run    t     | blocking (nitride|Al2O3, y=-0.010): n_nit   n_Al2O3   dEc    r            | tunnel (nitride|SiO2, y=-0.003): n_nit  n_SiO2  dEc  r')
for t in ('10us', '1ms', '10ms'):
    for tag, pat in src.items():
        codes, A = load(glob.glob(pat.format(t=t))[0]); ix = {c: 3 + i for i, c in enumerate(codes)}
        out = []
        for yy, ox in ((-0.010, 3), (-0.003, 5)):
            rs = []
            for xx in (1.25, 1.5, 1.75):
                m = (np.abs(A[:, 0] - xx) < 1e-9) & (np.abs(A[:, 1] - yy) < 1e-6)
                N = A[m & (A[:, ix[513]] == 4)][0]; O = A[m & (A[:, ix[513]] == ox)][0]
                dE = O[ix[114]] - N[ix[114]]
                rs.append(N[ix[106]] / (O[ix[106]] * np.exp(dE / kT)))
                if xx == 1.5: keep = (N[ix[106]], O[ix[106]], dE)
            out.append(f'{keep[0]:9.2e} {keep[1]:9.2e} {keep[2]:6.3f} ' + ' '.join(f'{r:8.3g}' for r in rs))
        print(f'{tag:6s} {t:5s} | ' + ' | '.join(out))
