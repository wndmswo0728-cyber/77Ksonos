import sys, glob, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad')
from strlib import load
S='/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad/'
D='/home/user/77Ksonos/results/atlas/V5_run2/'
q=1.602e-19
rd=lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])
src={('SONOS',77):S+'v5b_fb23cf9a-77_1/77_1',('SONOS',300):S+'v5b_0748cf2d-300_1/300_1',('TANOS',300):S+'v5b_6dc0a897-300_1/300_1',('TANS',300):S+'v5b_c9bac184-300/300'}
def integ(A,ix,code):
    m=A[:,ix[513]]==4; B=A[m]; key=np.round(B[:,0],7)*1e6+np.round(B[:,1],7); _,u=np.unique(key,return_index=True); B=B[u]
    xs=np.unique(np.round(B[:,0],7)); ys=np.unique(np.round(B[:,1],7))
    w=lambda v: dict(zip(v,np.r_[np.diff(v),0]/2+np.r_[0,np.diff(v)]/2)); wx,wy=w(xs),w(ys)
    a=np.array([wx[round(x,7)]*wy[round(y,7)] for x,y in zip(B[:,0],B[:,1])])
    return (B[:,ix[code]]*a).sum()*1e-12   # per um width
for (dev,T),base in src.items():
    print(f'===== {dev} {T} K')
    for st in ('PGM','ERS'):
        codes,A=load(glob.glob(f'{base}/{dev}_{st}_nt_*.str')[0]); ix={c:i+3 for i,c in enumerate(codes)}
        ne,nh=integ(A,ix,169),integ(A,ix,168)
        print(f'  {st} .str (0 V): trapped e {ne:.4e} /um, trapped h {nh:.4e} /um, q(h-e) {q*(nh-ne):.5e} C/um')
    for tag,t0f in (('PGM',lambda t:0.0),('ERS',lambda t:t[0]-1e-12)):
        L=rd(D+f'{dev}_TRNS_{tag}_temp_{T}.log'); t=L[:,0]; t0=t0f(t); tr=t-t0; dt=np.diff(np.r_[t0,t])
        Q=L[:,19]; Q0=0.0 if tag=='PGM' else Q[0]
        tend=1e-4 if tag=='PGM' else 5e-4; m=tr<=tend*1.0000001
        cur=L[:,15]+L[:,16]-L[:,17]-L[:,18]
        dQ=np.diff(np.r_[Q0,Q]); bad=(dQ[m]*(1 if tag=='ERS' else -1)<-1e-19).sum()
        print(f'  TRNS_{tag}: rows {len(t)} (pulse {m.sum()})  Q end of pulse {Q[m][-1]:.5e}  after 0 V hold {Q[-1]:.5e}  max|TunH| {np.abs(L[:,17]).max():.1e}  max|BlkH| {np.abs(L[:,18]).max():.1e}  '
              f'wrong-way steps {bad}  stored/injected(e) {(Q[m][-1]-Q0)/-(cur*dt)[m].sum():.4f}')
        # steps per decade and largest dt per decade
        s=[]
        for lo,hi in ((0,1e-8),(1e-8,1e-7),(1e-7,1e-6),(1e-6,1e-5),(1e-5,1e-4),(1e-4,tend)):
            mm=(tr>lo)&(tr<=hi)
            if mm.sum(): s.append(f'{hi:.0e}:{mm.sum()}/{dt[mm].max():.0e}')
        print('     steps/max dt per decade: '+'  '.join(s))
