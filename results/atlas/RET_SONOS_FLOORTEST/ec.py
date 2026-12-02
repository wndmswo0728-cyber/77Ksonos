import sys, glob; sys.path.insert(0, sys.argv[1])
from strlib import load
import numpy as np
kB = 8.617333e-5
for f in sys.argv[2:]:
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    B = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; B = B[np.argsort(B[:, 1])]
    T = B[0, ix[124]]; kT = kB * T
    Ec = B[:, ix[114]]; i0 = np.argmax(Ec)
    w = np.zeros(len(B)); y = B[:, 1] * 1e-4; w[:-1] += np.diff(y) / 2; w[1:] += np.diff(y) / 2
    nt = B[:, ix[169]]
    print(f'== {f.split("/")[-1][:44]} T {T:.0f}: Ec max at y {B[i0,1]:.5f}; hump above blocking edge {Ec[i0]-Ec[0]:.3f} eV = {(Ec[i0]-Ec[0])/kT:.1f} kT; above tunnel edge {Ec[i0]-Ec[-1]:.3f} eV = {(Ec[i0]-Ec[-1])/kT:.1f} kT')
    print('    y:  ' + ' '.join(f'{v:8.5f}' for v in B[:, 1]))
    print('    Ec: ' + ' '.join(f'{v:8.3f}' for v in Ec))
    print('    nt: ' + ' '.join(f'{v:8.2e}' for v in nt))
    tot = np.sum(nt * w)
    print(f'    int nt {tot:.3e} cm^-2; blocking edge row share {nt[0]*w[0]/tot*100:.1f} %; rows blocking side of Ec max (excl. edge) {np.sum((nt*w)[1:i0+1])/tot*100:.1f} %')
