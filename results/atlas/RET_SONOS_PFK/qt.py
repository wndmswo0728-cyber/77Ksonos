"""Q(t)/Q0 and tunnel/blocking currents: PFK vs P160 (python3 -I qt.py <folder with P160_300, P160_77, PFK_300, PFK_77>)."""
import sys, glob, os, numpy as np
B = sys.argv[1]
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
def f(d, k):
    return glob.glob(os.path.join(B, d, f'*_{k}_nt_*.log'))[0]
res = {}
for T in (300, 77):
    for d in (f'P160_{T}', f'PFK_{T}'):
        c, A = log(f(d, 'TRNS_Retention'))
        res[d] = (c, A)
        t = A[:, 0]; Q = A[:, c.index(3000)]
        print(f'{d:9s} steps {len(t)} t_end {t[-1]:.3e} Q0 {Q[0]:.6e} Qend {Q[-1]:.6e}')
print('cols', res['PFK_77'][0])
print('Q/Q0          ' + ' '.join(f'{d:>9s}' for d in ('P160_300', 'PFK_300', 'P160_77', 'PFK_77')))
for tt in (1e-6, 1e-3, 1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 3e8):
    out = []
    for d in ('P160_300', 'PFK_300', 'P160_77', 'PFK_77'):
        c, A = res[d]; t = A[:, 0]; Q = A[:, c.index(3000)]
        out.append(np.interp(np.log(tt), np.log(t), Q) / Q[0])
    print(f't {tt:8.0e}  ' + ' '.join(f'{x:9.5f}' for x in out))
