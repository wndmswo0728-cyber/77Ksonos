import sys, glob; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
S = sys.argv[1]; D = S + '/up_pf6/300/'
q, kB, eps0 = 1.602176634e-19, 8.617333e-5, 8.8541878e-12; kT = kB * 300
sig, Nt = 1e-13, 5e19
def rows(f, x0=1.5):
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    B = A[(np.abs(A[:, 0] - x0) < 1e-9) & (A[:, ix[513]] == 4)]; B = B[np.argsort(B[:, 1])]
    return B, ix
# thermal velocity from a no-emission run: 832 = sigma v n (Nt - nt)
B, ix = rows(glob.glob(D + 'DIAG_HF6_TANOS_1ms_PFB3_*.str')[0])
m = B[:, ix[106]] * (Nt - B[:, ix[169]]) > 1e20
v = B[m, ix[832]] / (sig * B[m, ix[106]] * (Nt - B[m, ix[169]]))
print('no-emission run (PFB3 = noEmit), 1 ms: v_th from 832 / (sigma n (Nt-nt)) per row:', ' '.join(f'{x:.3e}' for x in v))
vth = np.median(v)
B0, ix = rows(glob.glob(D + 'DIAG_HF6_TANOS_1ms_RATE_*.str')[0])
B1, _ = rows(glob.glob(D + 'DIAG_HF6_TANOS_1001us_RATE_*.str')[0])
dt = 1e-6
print(f'v_th used {vth:.4e} cm/s, sigma {sig}, Nt {Nt}')
print(' y(um)    F(MV/cm) nt(1ms)    dnt/dt(trap)  832(CB)     capture C    e_trap=(C-dnt/dt)/nt  e_CB=(C-832)/nt  e_PF(3-590, eps 7.5)')
for i in range(len(B0)):
    nt0, nt1 = B0[i, ix[169]], B1[i, ix[169]]; n = 0.5 * (B0[i, ix[106]] + B1[i, ix[106]]); nt = 0.5 * (nt0 + nt1)
    F = 0.5 * (B0[i, ix[103]] + B1[i, ix[103]])
    r832 = 0.5 * (B0[i, ix[832]] + B1[i, ix[832]])
    dnt = (nt1 - nt0) / dt
    C = sig * vth * n * (Nt - nt)
    et = (C - dnt) / nt; ec = (C - r832) / nt
    epf = 1e13 * np.exp(-(1.2 - np.sqrt(q * F * 100 / (np.pi * 7.5 * eps0))) / kT)
    print(f'{B0[i,1]:9.5f} {F/1e6:6.2f}  {nt:.4e}  {dnt:+.3e}  {r832:+.3e}  {C:.3e}  {et:+.3e}  {ec:+.3e}  {epf:.3e}')
