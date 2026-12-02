import sys, glob, os, numpy as np
sys.path.insert(0, sys.argv[1]); from strlib import load
A, B = sys.argv[2], sys.argv[3]
def log(p):
    cols=None; rows=[]
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols=[int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
runs = {'PF': glob.glob(A+'/2/*TRNS*.log')[0], 'noPF': glob.glob(A+'/3/*TRNS*.log')[0], 'PFB10': glob.glob(B+'/*TRNS*.log')[0]}
print('Q(t)/Q0 at 1e-3, 1e-2, 1e-1, 1 s; steps; tunnel e current at 1 s')
for g, p in runs.items():
    c, X = log(p); t = X[:, 0]; Q = X[:, c.index(3000)]
    print(f'{g:6s} Q0 {Q[0]:.6e}', ' '.join(f'{np.interp(np.log10(x), np.log10(t), Q)/Q[0]:.6f}' for x in (1e-3, 1e-2, 1e-1, 1)), f'steps {len(t)}', f'I_tun(1s) {X[-1, c.index(2279)]:+.3e} I_blk {X[-1, c.index(2280)]:+.2e}')
def rows(f):
    codes, M = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    R = M[(np.abs(M[:, 0] - 1.5) < 1e-9) & (M[:, ix[513]] == 4)]; return R[np.argsort(R[:, 1])], ix
for k in ('RET1ms', 'RET1s'):
    P, ix = rows(glob.glob(f'{A}/2/*_{k}_*.str')[0]); N, _ = rows(glob.glob(f'{A}/3/*_{k}_*.str')[0]); Bb, _ = rows(glob.glob(f'{B}/*_{k}_*.str')[0])
    print(f'== {k}: y | n PF | n PFB10 | ratio PF/PFB10 | n noPF | nt PF | nt PFB10 | nt noPF | 832 PF | 832 PFB10')
    for i in range(len(P)):
        print(f'  {P[i,1]:9.5f} {P[i,ix[106]]:9.3e} {Bb[i,ix[106]]:9.3e} {P[i,ix[106]]/Bb[i,ix[106]]:9.4e} {N[i,ix[106]]:9.2e}  {P[i,ix[169]]:.6e} {Bb[i,ix[169]]:.6e} {N[i,ix[169]]:.6e}  {P[i,ix[832]]:+.3e} {Bb[i,ix[832]]:+.3e}')
