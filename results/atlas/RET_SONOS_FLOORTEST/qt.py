import sys, glob, os, numpy as np
B, R = sys.argv[1], sys.argv[2]
def log(p):
    cols=None; rows=[]
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols=[int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
runs = {}
for n,g in (('1','PFtau'),('2','PF'),('3','noPF')):
    runs[g] = log(glob.glob(os.path.join(B,n,'*TRNS_Retention*.log'))[0])
runs['P160'] = log(os.path.join(R,'SONOS_RET_P160_TRNS_Retention_77K.log'))
tq = [1e-6,1e-5,1e-4,1e-3,1e-2,1e-1,1]
print('Q(t)/Q(1e-6 s), Q0 C/um')
for g,(c,A) in runs.items():
    t=A[:,0]; Q=A[:,c.index(3000)]
    vals=[np.interp(np.log10(x), np.log10(t), Q)/Q[0] for x in tq]
    print(f'{g:6s} Q0 {Q[0]:.6e} steps<=1s {np.sum(t<=1+1e-9):3d} ', ' '.join(f'{v:.6f}' for v in vals))
print('\nintegrals 1e-6..1 s: dQ, int tunnel e (2279), int blk e (2280), int tun h(2281), int blk h (2282), int terminal sum')
for g,(c,A) in runs.items():
    t=A[:,0]; m=t<=1+1e-9; t=t[m]; Q=A[m,c.index(3000)]
    it={k:np.trapezoid(A[m,c.index(k)],t) for k in (2279,2280,2281,2282)}
    ts=sum(np.trapezoid(A[m,c.index(k)],t) for k in (20,21,22,23))
    print(f'{g:6s} dQ {Q[-1]-Q[0]:+.4e} TunE {it[2279]:+.4e} BlkE {it[2280]:+.3e} TunH {it[2281]:+.2e} BlkH {it[2282]:+.2e} term {ts:+.3e}')
print('\ncurrents at selected t: tunnel e (2279), blk e (2280)')
for g,(c,A) in runs.items():
    t=A[:,0]
    print(g, ' '.join(f'{x:.0e}:{np.interp(np.log10(x),np.log10(t),A[:,c.index(2279)]):+.2e}/{np.interp(np.log10(x),np.log10(t),A[:,c.index(2280)]):+.1e}' for x in (1e-5,1e-3,1e-1,1)))
