import numpy as np
S='/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad/up_pd100/'
R='/home/user/77Ksonos/results/atlas/'
rd=lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])
def qat(A,tt):
    t,Q=A[:,0],A[:,19]; m=(t>0)&(t<=1.0000001e-4)
    return np.interp(np.log10(tt),np.log10(t[m]),Q[m],right=np.nan)
pairs=[('SONOS 300 K','SONOS_D100_300.log',R+'V5_300K/SONOS_TRNS_PGM_temp_300.log'),
       ('TANOS 300 K','TANOS_D100_300.log',R+'V5_300K/TANOS_TRNS_PGM_temp_300.log'),
       ('SONOS 77 K (old, FD all regions)','SONOS_D100_77.log',R+'V5_SONOS_PD_allFD/TRNS_PGM_D50_SONOS_allFD_temp_77.log')]
ts=[1e-9,1e-8,3e-8,1e-7,3e-7,1e-6,2e-6,1e-5,3e-5,1e-4]
for name,a,b in pairs:
    A=rd(S+a); B=rd(b)
    tA=A[:,0]; tB=B[:,0]
    print(f'== {name}: D100 rows {len(A)} (t_end {tA[-1]:.3e})  D50 rows to 1e-4 {(tB<=1.0000001e-4).sum()}  max|TunH| D100 {np.abs(A[:,17]).max():.1e} D50 {np.abs(B[tB<=1.0000001e-4,17]).max():.1e}')
    for t in ts:
        qa=qat(A,t) if t<=tA[-1]*1.0000001 else np.nan; qb=qat(B,t)
        print(f'   t {t:.0e}: Q D100 {qa:+.5e}  D50 {qb:+.5e}  D50/D100 {qb/qa if qa==qa else float("nan"):.5f}')
    # step size statistics of the D100 run
    dt=np.diff(np.r_[0,tA])
    for lo,hi in ((1e-9,1e-8),(1e-8,1e-7),(1e-7,1e-6),(1e-6,1e-5),(1e-5,1e-4)):
        m=(tA>lo)&(tA<=hi)
        if m.sum(): print(f'   D100 t {lo:.0e}..{hi:.0e}: steps {m.sum()} max dt {dt[m].max():.2e} min dt {dt[m].min():.2e}')
