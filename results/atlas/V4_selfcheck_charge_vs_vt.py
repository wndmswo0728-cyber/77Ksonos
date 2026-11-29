import glob, numpy as np
q, e0 = 1.602e-19, 8.854e-14
S = '/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad'
def prof(p):
    C, codes, N = {}, None, {}
    for l in open(p, errors='ignore'):
        if l.startswith('c '):
            a = l.split(); C[int(a[1])] = (float(a[2]), float(a[3]))
        elif l.startswith('s '): codes = [int(x) for x in l.split()[2:]]
        elif l.startswith('n '):
            a = l.split()
            if a[2] == '2': N[int(a[1])] = [float(x) for x in a[3:]]
    ix = {c: i for i, c in enumerate(codes)}
    a = np.array([(C[k + 1][0], C[k + 1][1], v[ix[169]] - v[ix[168]]) for k, v in N.items()])
    ys = np.unique(np.round(a[:, 1], 6))
    net = np.array([a[(np.round(a[:, 1], 6) == y) & (a[:, 0] > 1.0001) & (a[:, 0] < 1.9999), 2].mean() for y in ys])
    return ys * 1e-4, net            # cm, electrons-holes cm^-3
def vt(log):
    a = np.array([[float(x) for x in l.split()[1:]] for l in open(log) if l.startswith('d ')])
    vg, i = a[:, 0], np.abs(a[:, 8]); m = i > 1e-30; vg, i = vg[m], i[m]
    k = np.where((i[:-1] < 1e-9) & (i[1:] >= 1e-9))[0][0]
    return vg[k] + (np.log10(1e-9) - np.log10(i[k])) / (np.log10(i[k + 1]) - np.log10(i[k])) * (vg[k + 1] - vg[k])
for dev, eb in (('SONOS', 3.9), ('TANOS', 9.3)):
    for T in (300, 77):
        R = f'/home/user/77Ksonos/results/atlas/V4_{dev}_{T}K/'
        v0 = vt(R + f'{dev}_initial_temp_{T}.log')
        for st in ('PGM', 'ERS'):
            p = glob.glob(f'{S}/v4_{dev}/{dev}/{T}/{dev}_{st}_nt_*.str')[0]
            y, n = prof(p)
            ytop = y.min()                                   # nitride/blocking interface
            w = 8e-7 / eb + (y - ytop) / 7.5                 # distance term from the gate, cm / eps_r
            dv_exp = q * np.trapezoid(n * w, y) / e0          # V (electrons -> positive shift)
            dv_read = vt(R + f'{dev}_{st}_temp_{T}.log') - v0
            print(f'{dev} {T:3d} K {st}: dVT from saved charge (1-D) {dv_exp:7.4f} V   dVT from V4 read {dv_read:7.4f} V   difference {1000*(dv_read-dv_exp):7.1f} mV')
