import sys, glob, os, numpy as np
sys.path.insert(0, sys.argv[1]); from strlib import load
q = 1.602176634e-19
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    L = np.array(rows); return L[:, 0], L[:, cols.index(3000)], L[:, cols.index(2279)]
for tag, d, kind, tt in [(a, b, c, e) for a, b in (('BDF20', sys.argv[2]), ('BDF80', sys.argv[2]), ('DTT', sys.argv[3])) for c, e in (('RET1e4s', 1e4), ('RET3e4s', 3e4), ('RETEN', 3e8))]:
    f = glob.glob(os.path.join(d, f'TANOS_RET_{tag}_{kind}_nt_*.str'))
    if not f: continue
    codes, A = load(f[0]); ix = {c: 3 + i for i, c in enumerate(codes)}
    N = A[(np.abs(A[:, 0] - 1.5) < 1e-9) & (A[:, ix[513]] == 4)]; N = N[np.argsort(N[:, 1])]
    y = N[:, 1] * 1e-4; w = np.zeros(len(N)); w[:-1] += np.diff(y) / 2; w[1:] += np.diff(y) / 2
    t, Q, I = log(glob.glob(os.path.join(d, f'TANOS_RET_{tag}_TRNS_Retention_nt_*.log'))[0])
    j = np.argmin(np.abs(t - tt)); jj = j - 1
    while t[j] - t[jj] < 1e-6 * t[j]: jj -= 1
    dqdt = (Q[j] - Q[jj]) / (t[j] - t[jj])
    s830 = np.sum(N[:, ix[830]] * w) * q * 1e-8 if 830 in ix else np.nan
    s832 = np.sum(N[:, ix[832]] * w) * q * 1e-8 if 832 in ix else np.nan
    print(f'{tag:5s} {kind:7s} nt ' + ' '.join(f'{x:.2e}' for x in N[:, ix[169]]) + f' | n max {N[:, ix[106]].max():.1e}')
    print(f'      830 rows ' + ' '.join(f'{x:+.1e}' for x in N[:, ix[830]]) + f' | int830 {s830:+.2e} int832 {s832:+.2e} dQ/dt {dqdt:+.2e} (dt {t[j]-t[jj]:.3g}) 2279 {I[j]:+.2e}')
