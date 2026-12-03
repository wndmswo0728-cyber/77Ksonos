"""TANOS 300 K retention time-step test (DTT) vs the PFK runs.
python3 -I dtt.py <DTT log> <PFK 300 K log> <PFK 77 K log> [<DTT .str folder> <strlib dir>]
Logs here: TANOS_RET_DTT_TRNS_Retention_300K.log, ../RET_TANOS_TANS_PFK/TANOS_RET_PFK_TRNS_Retention_{300,77}K.log.
.str (optional, user upload): TANOS_RET_DTT_RET1e4s_*.str / RET3e4s_*.str with sonos.rates; strlib in ../RET_SONOS_FLOORTEST.
"""
import sys, glob, os, numpy as np
q = 1.602176634e-19
Q0 = -9.909049e-15   # PGM read netcharge (C/um), same in all PFK runs and in DTT (identical part 1)


def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    L = np.array(rows)
    return L[:, 0], L[:, cols.index(3000)], L[:, cols.index(2279)]


R = {'DTT 300 K': log(sys.argv[1]), 'PFK 300 K': log(sys.argv[2]), 'PFK 77 K': log(sys.argv[3])}
tD, QD, _ = R['DTT 300 K']; tP, QP, _ = R['PFK 300 K']
k = 0
while k < min(len(tD), len(tP)) and abs(tD[k] - tP[k]) <= 1e-9 * tP[k] and QD[k] == QP[k]: k += 1
print(f'1) DTT = PFK 300 K row by row (t and netcharge identical) up to t = {tD[k - 1]:.4g} s ({k} rows)')

ts = [1, 100, 1e3, 3e3, 1e4, 2e4, 3e4, 1e5, 1e6, 3e8]
print('2) Q/Q0 (Q0 = PGM read netcharge)\n   t (s)     ' + ''.join(f'{x:>8.0e}' for x in ts))
for n, (t, Q, _) in R.items():
    print(f'   {n:10s}' + ''.join(f'{np.interp(np.log(x), np.log(t), Q) / Q0:8.4f}' if x <= t[-1] * 1.0001 else f'{"-":>8s}' for x in ts))

print('3) balance = -(sum of end-of-step tunnel current 2279 x dt) / dQ per window (1 = all loss through the tunnel oxide)')
print('   window            DTT: steps  med dt   dQ (C/um)   ratio |  PFK 300 K: steps  med dt   dQ (C/um)   ratio')
edges = [1e2, 3e2, 1e3, 2e3, 3e3, 5e3, 1e4, 1.5e4, 2e4, 2.5e4, 3e4]
for a, b in zip(edges[:-1], edges[1:]):
    s = []
    for n in ('DTT 300 K', 'PFK 300 K'):
        t, Q, I = R[n]; m = np.where((t > a) & (t <= b * (1 + 1e-9)))[0]
        if len(m) == 0:
            s.append(f'{"-":>36s}'); continue
        dt = t[m] - t[m - 1]; dQ = Q[m[-1]] - Q[m[0] - 1]
        s.append(f'{len(m):5d} {np.median(dt):7.1f} {dQ:+.3e} {-np.sum(I[m] * dt) / dQ:7.3f}')
    print(f'   {a:7.1e}-{b:7.1e}   ' + '   |  '.join(s))

if len(sys.argv) > 5:
    sys.path.insert(0, sys.argv[5]); from strlib import load
    e0, kB = 8.8541878e-12, 8.617333e-5
    for kind, tt in (('RET1e4s', 1e4), ('RET3e4s', 3e4)):
        codes, A = load(glob.glob(os.path.join(sys.argv[4], f'*_{kind}_nt_*.str'))[0]); ix = {c: 3 + i for i, c in enumerate(codes)}
        N = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; N = N[np.argsort(N[:, 1])]
        y = N[:, 1] * 1e-4; w = np.zeros(len(N)); w[:-1] += np.diff(y) / 2; w[1:] += np.diff(y) / 2
        E = N[:, ix[103]]
        ePF = 1e13 * np.exp(-(1.2 - np.sqrt(q * E * 100 / (np.pi * 7.5 * e0))) / (kB * 300))
        s830, s832 = (np.sum(N[:, ix[c]] * w) * q * 1e-8 for c in (830, 832))   # cm^-2 s^-1 -> A/um (x uniform, Lg 1 um)
        j = np.argmin(np.abs(tD - tt)); dqdt = (QD[j] - QD[j - 1]) / (tD[j] - tD[j - 1])
        print(f'4) {kind} (x = 1.5 um, nitride rows blocking side -> tunnel side)')
        print('   nt     ', ' '.join(f'{x:.2e}' for x in N[:, ix[169]]))
        print('   E MV/cm', ' '.join(f'{x / 1e6:8.2f}' for x in E))
        print('   e_PF /s', ' '.join(f'{x:.2e}' for x in ePF), f'  (e_PF x dt.max 30 s, max {ePF.max() * 30:.3f})')
        print(f'   int 830 {s830:+.3e}, int 832 {s832:+.3e} A/um; last step dQ/dt {dqdt:+.3e}, 2279 {R["DTT 300 K"][2][j]:+.3e}; '
              f'-(830+832)/(dQ/dt) {-(s830 + s832) / dqdt:.2f}')
