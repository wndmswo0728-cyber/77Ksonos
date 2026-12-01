import sys, glob, numpy as np
D = sys.argv[1]; dev = sys.argv[2]
rd = lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])
def vt(L, Ic=1e-9):
    vg, i = L[:, 0], np.abs(L[:, 8])
    out = {}
    for c in (1e-9, 1e-8, 1e-7):
        k = np.where((i[:-1] < c) & (i[1:] >= c))[0]
        if len(k):
            k = k[0]; out[c] = vg[k] + (np.log10(c) - np.log10(i[k])) / (np.log10(i[k + 1]) - np.log10(i[k])) * (vg[k + 1] - vg[k])
    gm = np.gradient(i, vg); j = np.argmax(gm)
    out['gm'] = vg[j] - i[j] / gm[j] - 0.05; out['gmmax'] = gm[j]
    m = (i > 1e-11) & (i < 1e-9)
    if m.sum() >= 2:
        p = np.polyfit(np.log10(i[m]), vg[m], 1); out['SS'] = p[0] * 1000
    out['Q'] = L[0, 12]; out['range'] = (vg[0], vg[-1]); out['n'] = len(vg); out['imax'] = i.max()
    return out
R = {}
for st in ('initial', 'PGM', 'ERS'):
    L = rd(glob.glob(f'{D}/{dev}_{st}_nt*.log')[0]); R[st] = vt(L)
    o = R[st]
    print(f"{dev} {st:7s}: Vg {o['range'][0]:.1f}->{o['range'][1]:.1f} ({o['n']} pts)  VT(1e-9) {o.get(1e-9, float('nan')):.4f}  VT(1e-8) {o.get(1e-8, float('nan')):.4f}  "
          f"VT(1e-7) {o.get(1e-7, float('nan')):.4f}  VT_gm {o['gm']:.4f}  gm_max {o['gmmax']:.3e}  SS {o.get('SS', float('nan')):.1f} mV/dec  Q {o['Q']:.5e}  Imax {o['imax']:.2e}")
print(f"{dev} MW(1e-9 A) = {R['PGM'][1e-9]-R['ERS'][1e-9]:.4f} V   dVT_PGM {R['PGM'][1e-9]-R['initial'][1e-9]:.4f}  dVT_ERS(from PGM) {R['PGM'][1e-9]-R['ERS'][1e-9]:.4f}  ERS-initial {R['ERS'][1e-9]-R['initial'][1e-9]:.4f}")
for tag in ('PGM', 'ERS'):
    T = rd(glob.glob(f'{D}/TRNS_{tag}_nt*.log')[0]); t = T[:, 0]
    print(f"TRNS_{tag}: rows {len(t)}  t_end {t[-1]:.4e}  Q_end {T[-1,19]:.5e}  max|TunH| {np.abs(T[:,17]).max():.2e}  max|BlkH| {np.abs(T[:,18]).max():.2e}  "
          f"Q nonmonotonic steps {(np.diff(T[:,19])*(1 if tag=='PGM' else -1) > 1e-19).sum()}")
