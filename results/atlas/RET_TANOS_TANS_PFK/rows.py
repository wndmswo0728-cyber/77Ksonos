"""Nitride rows (x = 1.5 um, region 4) of the PGM and RETEN (3e8 s) .str of the PFK runs: trapped nt, free n, |E|, ATLAS net capture
rate 832 (RETEN, sonos.rates) and the implied trap emission e = (k sigma v n (Nt-nt) - 832)/nt (k = 13.59, FLOORTEST fit) vs the PF
formula Eq. 3-590 with the physical values (PF.B 1e13, barrier 1.2 eV, eps 7.5 assumed for Si3N4; = PFK values, Eq. unchanged).
python3 -I rows.py <folder with <DEV>/<T>/> <dir with strlib.py> [DEV ...]"""
import sys, glob, os
B = sys.argv[1]; sys.path.insert(0, sys.argv[2]); DEVS = sys.argv[3:] or ['TANOS', 'TANS']
from strlib import load
import numpy as np
kB, kBJ, m0, q, e0 = 8.617333e-5, 1.380649e-23, 9.1093837e-31, 1.602176634e-19, 8.8541878e-12
sig, Nt, k = 1e-14, 5e19, 13.59
def rows(p):
    codes, A = load(p); ix = {c: 3 + i for i, c in enumerate(codes)}
    R = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; R = R[np.argsort(R[:, 1])]
    return ix, R
for dev in DEVS:
    for T in (300, 77):
        for kind in ('PGM', 'RETEN'):
            ix, R = rows(glob.glob(os.path.join(B, dev, str(T), f'*_{kind}_nt_*.str'))[0])
            Tl = R[0, ix[124]]; kT = kB * Tl; v = np.sqrt(3 * kBJ * Tl / m0) * 100
            y = R[:, 1]; nt = R[:, ix[169]]; n = R[:, ix[106]]; E = R[:, ix[103]]
            w = np.zeros(len(R)); yc = y * 1e-4; w[:-1] += np.diff(yc) / 2; w[1:] += np.diff(yc) / 2
            tot = np.sum(nt * w)
            print(f'===== {dev} {T} K {kind} (T lattice {Tl:.1f}): int nt {tot:.4e} cm^-2 (x q x Lg 1 um = {tot*1.602177e-19*1e-8:.4e} C/um if uniform), '
                  f'blocking-edge row share {nt[0]*w[0]/tot*100:.1f} %, tunnel-edge row share {nt[-1]*w[-1]/tot*100:.1f} %, y {y[0]:.5f}..{y[-1]:.5f}')
            if kind == 'PGM': continue
            ePF = 1e13 * np.exp(-(1.2 - np.sqrt(q * E * 100 / (np.pi * 7.5 * e0))) / kT)
            for i in range(len(R)):
                r = R[i, ix[832]]; a = k * sig * v * n[i] * (Nt - nt[i])
                s = f'    y {y[i]:8.5f} |E| {E[i]/1e6:5.2f} MV/cm nt {nt[i]:9.3e} n {n[i]:9.2e} ePF {ePF[i]:8.1e}  832 {r:10.3e}'
                if nt[i] > 1e15: s += f'  e_impl {(a - r) / nt[i]:9.2e}'
                print(s)
