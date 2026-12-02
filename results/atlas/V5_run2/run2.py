import numpy as np, sys
D='/home/user/77Ksonos/results/atlas/V5_run2/'
rd=lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])
def vg_at(L,c):
    vg,i=L[:,0],np.abs(L[:,8]); k=np.where((i[:-1]<c)&(i[1:]>=c))[0]
    if not len(k): return np.nan
    k=k[0]; return vg[k]+(np.log10(c)-np.log10(i[k]))/(np.log10(i[k+1])-np.log10(i[k]))*(vg[k+1]-vg[k])
def info(L):
    vg,i=L[:,0],np.abs(L[:,8]); g=np.gradient(i,vg); j=np.argmax(g)
    ss=(vg_at(L,1e-8)-vg_at(L,1e-11))/3*1e3
    return dict(v9=vg_at(L,1e-9),v8=vg_at(L,1e-8),v7=vg_at(L,1e-7),vgm=vg[j]-i[j]/g[j]-0.05,gm=g[j],gmend=(j>=len(vg)-2),ss=ss,
                rng=(vg[0],vg[-1]),imin=i.min(),iend=i[-1],Q=L[0,12],n=len(vg),mono=(np.diff(i[vg>vg[np.argmin(i)]])<0).sum())
for dev,T in (('SONOS',300),('SONOS',77),('TANOS',300),('TANS',300)):
    R={st:info(rd(D+f'{dev}_{st}_temp_{T}.log')) for st in ('initial','PGM','ERS')}
    print(f'===== {dev} {T} K')
    for st,o in R.items():
        print(f"  {st:7s} Vg {o['rng'][0]:.1f}->{o['rng'][1]:.1f} ({o['n']})  VT 1e-9 {o['v9']:.4f}  1e-8 {o['v8']:.4f}  1e-7 {o['v7']:.4f}  gm-VT {o['vgm']:.4f}  "
              f"gm_max {o['gm']:.3e}{' AT END' if o['gmend'] else ''}  SS {o['ss']:.1f}  Imin {o['imin']:.1e} Iend {o['iend']:.2e}  Q {o['Q']:.5e}  nonmono {o['mono']}")
    P,E,I=R['PGM'],R['ERS'],R['initial']
    print(f"  MW(1e-9) {P['v9']-E['v9']:.4f}  MW(gm) {P['vgm']-E['vgm']:.4f}  dVT_PGM {P['v9']-I['v9']:.4f}  ERS-init {E['v9']-I['v9']:.4f}  removed {100*(P['Q']-E['Q'])/P['Q']:.1f} %")
