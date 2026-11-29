import sys, glob, numpy as np
sys.path.insert(0, sys.argv[1])
from strlib import load
hbar, m0, q = 1.054571817e-34, 9.1093837e-31, 1.602176634e-19
def profile(f):
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    xs = np.unique(A[:, 0]); x0 = xs[np.argmin(np.abs(xs - 1.5))]
    B = A[(A[:, 0] == x0)]
    ox = B[(B[:, ix[513]] == 5) & (B[:, 1] < -1e-5)]; ox = ox[np.argsort(ox[:, 1])]
    sl = (ox[-1, ix[114]] - ox[-2, ix[114]]) / (ox[-1, 1] - ox[-2, 1])
    yo = np.append(ox[:, 1], 0.0); Eo = np.append(ox[:, ix[114]], ox[-1, ix[114]] - sl * ox[-1, 1])
    S6 = B[B[:, ix[513]] == 6]; S6 = S6[np.argsort(S6[:, 1])]
    ninv = np.trapezoid(S6[:, ix[106]], S6[:, 1] * 1e-4)
    si = S6[np.argmin(np.abs(S6[:, 1]))]
    print(f'   N_inv (integral of n in Si at x=1.5) = {ninv:.3e} cm^-2')
    return yo * 1e-6, Eo, si[ix[114]], si[ix[106]]
def J(y, Ecox, Ec_si, kT, Ef=0.0, m=0.3, nE=4000):
    eps = np.linspace(0, 1.0, nE)            # energy above the Si surface Ec (eV)
    E = Ec_si + eps
    yy = np.linspace(y.min(), y.max(), 2000); U = np.interp(yy, y, Ecox)
    T = np.empty_like(E)
    for i, e in enumerate(E):
        k = np.sqrt(np.clip(2 * m * m0 * q * (U - e), 0, None)) / hbar
        T[i] = np.exp(-2 * np.trapezoid(k, yy))
    supply = kT * np.log1p(np.exp((Ef - E) / kT))
    w = T * supply
    return np.trapezoid(w, eps), eps, T, supply
out = {}
for t, kT in (('300', 0.025852), ('77', 0.0066354)):
    f = glob.glob(f'{sys.argv[2]}/DIAG_test/{t}/DIAG_INJ_SONOS_PGM1ns_*.str')[0]
    y, Ecox, Ecs, ns = profile(f)
    j, eps, T, sup = J(y, Ecox, Ecs, kT)
    w = T * sup; mean = np.trapezoid(eps * w, eps) / np.trapezoid(w, eps)
    E0 = 1 / np.gradient(np.log(T), eps)[0]
    out[t] = j
    print(f'{t} K: Si surface Ec-Ef {Ecs:+.4f} eV, n_s {ns:.3e}; oxide Ec at Si side {Ecox[np.argmax(y)]:.3f}, at nitride side {Ecox[np.argmin(y)]:.3f} eV; '
          f'T(Ec) {T[0]:.3e}, E0 = dE/dlnT {E0*1000:.1f} meV; mean tunneling energy above Ec {mean*1000:.1f} meV; integral {j:.4e}')
print(f'ratio 300K/77K (Eq. 3-564 with the .str band edges, Boltzmann E_F from ATLAS) = {out["300"]/out["77"]:.2f}; ATLAS log ratio 8.27e-10/1.377e-10 = {8.27e-10/1.377e-10:.2f}')
def F12(eta):
    x = np.linspace(0, max(60, eta + 60), 200001)
    return 2 / np.sqrt(np.pi) * np.trapezoid(np.sqrt(x) / (1 + np.exp(np.clip(x - eta, -700, 700))), x)
def eta_fd(r):
    lo, hi = -20.0, 3000.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if F12(mid) < r else (lo, mid)
    return mid
for t, kT, Nc in (('300', 0.025852, 2.8e19), ('77', 0.0066354, 2.8e19*(77/300)**1.5)):
    f = glob.glob(f'{sys.argv[2]}/DIAG_test/{t}/DIAG_INJ_SONOS_PGM1ns_*.str')[0]
    y, Ecox, Ecs, ns = profile(f)
    print(f'{t} K: n_s/Nc {ns/Nc:.0f}: Boltzmann Ef-Ec {np.log(ns/Nc)*kT*1000:.1f} meV, 3-D Fermi-Dirac Ef-Ec for the same n_s {eta_fd(ns/Nc)*kT*1000:.0f} meV')
