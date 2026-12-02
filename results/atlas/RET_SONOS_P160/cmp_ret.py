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
for T in (300, 77):
    print(f'===== {T} K')
    res = {}
    for d in (str(T), f'P160_{T}'):
        c, A = log(f(d, 'TRNS_Retention'))
        t = A[:, 0]; Q = A[:, c.index(3000)]
        res[d] = (t, Q, c, A)
        print(d, 'steps', len(t), 't_end %.3e' % t[-1], 'Q0 %.5e' % Q[0], 'Qend %.5e' % Q[-1])
    for tt in (1e-6, 1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 3e8):
        out = []
        for d in (str(T), f'P160_{T}'):
            t, Q, c, A = res[d]
            q = np.interp(np.log(tt), np.log(t), Q)
            out.append(q / Q[0])
        print('t %8.0e  Q/Q0 64bit %.4f  P160 %.4f  diff %+.4f' % (tt, out[0], out[1], out[1] - out[0]))
