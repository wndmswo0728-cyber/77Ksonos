import sys, glob, numpy as np
D = sys.argv[1]
rd = lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p, errors='ignore') if l.startswith('d ')])
res = {}
for t in ('300', '77'):
    A = rd(glob.glob(f'{D}/DIAG_test/{t}/DIAG_INJ_*.log')[0])
    V = rd(glob.glob(f'{D}/{t}/SONOS_TRNS_PGM_*.log')[0])
    tt, q = A[:, 0], A[:, 19]
    m = V[:, 0] <= tt[-1] * (1 + 1e-9)
    qv = np.interp(tt, V[m, 0], V[m, 13])
    print(f'== {t} K: rows {len(A)}, t_end {tt[-1]:.3e} s; netcharge DIAG vs V4 max rel diff {np.max(np.abs(q[5:]/qv[5:]-1)):.1e}; Q(10ns) {q[-1]:.4e} C/um')
    res[t] = A
cols = {13: '2232', 14: '2233', 15: 'TunE 2279', 16: 'BlkE 2280', 17: 'TunH 2281', 18: 'BlkH 2282'}
print('time(s)   ' + '  '.join(f'{t}K:{n:>9s}' for t in ('300', '77') for n in ('Q', 'TunE', 'BlkE', 'dQ/dt')))
for tq in (1e-10, 2e-10, 5e-10, 1e-9, 2e-9, 5e-9, 1e-8):
    row = []
    for t in ('300', '77'):
        A = res[t]; tt = A[:, 0]
        dq = np.gradient(A[:, 19], tt)
        row += [np.interp(tq, tt, A[:, 19]), np.interp(tq, tt, A[:, 15]), np.interp(tq, tt, A[:, 16]), np.interp(tq, tt, dq)]
    print(f'{tq:.1e} ' + ' '.join(f'{v:12.3e}' for v in row))
for t in ('300', '77'):
    A = res[t]; tt = A[:, 0]
    I = np.concatenate([[0], np.cumsum(0.5 * (A[1:, 15] + A[:-1, 15]) * np.diff(tt))])
    B = np.concatenate([[0], np.cumsum(0.5 * (A[1:, 16] + A[:-1, 16]) * np.diff(tt))])
    print(f'{t} K: integral TunE dt {I[-1]:.4e}, BlkE dt {B[-1]:.4e}, Q(10ns) {A[-1,19]:.4e}; 2232==2279? {np.allclose(A[:,13],A[:,15])} 2233==2280? {np.allclose(A[:,14],A[:,16])}; max|TunH| {np.abs(A[:,17]).max():.2e} max|BlkH| {np.abs(A[:,18]).max():.2e}')
