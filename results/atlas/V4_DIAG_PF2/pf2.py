import sys, glob, numpy as np
D = sys.argv[1]
rd = lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p, errors='ignore') if l.startswith('d ')])
for test, times in (('HF', (1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2)), ('RET', (1e-3, 1, 10, 100, 1e3, 1e4))):
    print(f'######## {test}')
    for tag in ('noEmit', 'PFon'):
        A = rd(glob.glob(f'{D}/DIAG_{test}_TANOS_{tag}_*.log')[0]); t = A[:, 0]
        cum = lambda y: np.concatenate([[0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(t))])
        Q = A[:, 19]; tun = cum(A[:, 15]); blk = cum(A[:, 16]); term = cum(A[:, 3] + A[:, 6] + A[:, 9] + A[:, 12])
        print(f'== {tag}: rows {len(A)}  Q(first row) {Q[0]:.5e} at t {t[0]:.1e}')
        print('   t        Vg     Q           TunE(now)   BlkE(now)  | int TunE   int BlkE   | sum I(now)  -dQ/dt(now)')
        dQ = np.gradient(Q, t)
        for tq in times:
            k = np.argmin(np.abs(np.log(t / tq)))
            r = A[k]
            print(f'   {t[k]:.1e} {r[1]:5.2f} {Q[k]:.5e} {r[15]:+.3e} {r[16]:+.3e} | {tun[k]:+.3e} {blk[k]:+.3e} | {r[3]+r[6]+r[9]+r[12]:+.3e} {-dQ[k]:+.3e}')
