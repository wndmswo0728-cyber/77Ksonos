import sys, glob, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad')
from strlib import load
S = '/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad'
F = {'Ec': 114, 'Ev': 113, 'psi': 100, 'n': 106, 'p': 107, 'nt': 169, 'pt': 168, 'J': 108, 'Jn': 211, 'Jp': 210, 'E': 103}
def cut(p, x0=1.5):
    codes, A = load(p); ix = {c: i + 3 for i, c in enumerate(codes)}
    m = np.abs(A[:, 0] - x0) < 1e-6
    B = A[m]; B = B[np.argsort(B[:, 1])]
    z = np.zeros(len(B))
    return {k: (B[:, ix[c]] if c in ix else z) for k, c in F.items()} | {'y': B[:, 1], 'reg': B[:, ix[513]]}
out = {}
for dev in ('SONOS', 'TANOS'):
    for T in (300, 77):
        for st in ('initial', 'PGM', 'ERS'):
            p = glob.glob(f'{S}/v4_{dev}/{dev}/{T}/{dev}_{st}_nt_*.str')[0]
            out[(dev, T, st)] = cut(p)
np.save(f'{S}/cuts.npy', out, allow_pickle=True)
print('y range of cut', out[('SONOS',300,'initial')]['y'].min(), out[('SONOS',300,'initial')]['y'].max(), 'points', len(out[('SONOS',300,'initial')]['y']))
for (dev, T, st), c in out.items():
    y, reg = c['y'], c['reg']
    si = (reg == 6)
    ys = np.where(si & (y >= 0))[0]; i0 = ys[np.argmin(y[ys])]          # Si surface node
    ib = ys[np.argmin(abs(y[ys] - 0.3))]                                 # deep Si
    nit = (reg == 4)
    print(f'{dev} {T:3d} {st:7s} Si surf: Ec {c["Ec"][i0]:6.3f} Ev {c["Ev"][i0]:6.3f}  psi_s-psi_b {c["psi"][i0]-c["psi"][ib]:6.3f} V  n {c["n"][i0]:8.2e} p {c["p"][i0]:8.2e} | '
          f'nit Ec min/max {c["Ec"][nit].min():6.3f}/{c["Ec"][nit].max():6.3f} | nt max {c["nt"][nit].max():8.2e} pt max {c["pt"][nit].max():8.2e} | '
          f'|J| Si surf {c["J"][i0]:8.2e} max nitride {c["J"][nit].max():8.2e} A/cm2')
