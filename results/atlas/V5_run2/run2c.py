import sys, glob, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad')
from strlib import load
S='/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad/'
q,e0=1.602e-19,8.854e-14
src={('SONOS',300):S+'v5b_0748cf2d-300_1/300_1',('SONOS',77):S+'v5b_fb23cf9a-77_1/77_1',('TANOS',300):S+'v5b_6dc0a897-300_1/300_1',('TANS',300):S+'v5b_c9bac184-300/300'}
eb={'SONOS':3.9,'TANOS':9.3,'TANS':9.3}
for (dev,T),base in src.items():
    print(f'################ {dev} {T} K')
    prof={}
    for st in ('initial','PGM','ERS','PGM_pulse','ERS_pulse'):
        f=glob.glob(f'{base}/{dev}_{st}_nt_*.str')
        if not f: print(st,'missing'); continue
        codes,A=load(f[0]); ix={c:i+3 for i,c in enumerate(codes)}; r=A[:,ix[513]]
        g=lambda c: A[:,ix[c]] if c in ix else np.zeros(len(A))
        c=A[np.abs(A[:,0]-1.5)<1e-6]; c=c[np.argsort(c[:,1],kind='stable')]
        y=c[:,1]; reg=c[:,ix[513]]
        def val(rr,yy,k):
            m=reg==rr; i=np.argmin(np.abs(y[m]-yy)); return c[m][i,ix[k]]
        tox=abs(y[reg==5].min())
        Etun=-(val(5,0.0,100)-val(5,-tox,100))/(tox*1e-4); Eblk=-(val(3,-tox-0.007,100)-val(3,-tox-0.015,100))/(0.008e-4)
        m=reg==4; yn=y[m]*1e-4; _,u=np.unique(np.round(yn,12),return_index=True)
        nt=c[m][u,ix[169]] if 169 in ix else np.zeros(len(u)); pt=c[m][u,ix[168]] if 168 in ix else np.zeros(len(u))
        nn=c[m][u,ix[106]]; pp=c[m][u,ix[107]]; yy=yn[u]
        sheet=q*np.trapezoid(pt-nt+pp-nn,yy); lhs=e0*(3.9*Etun-eb[dev]*Eblk)
        si=(reg==6)&(y>=0); i0=np.argmin(y[si]); psis=c[si][i0,ix[100]]-c[si][np.argmin(abs(y[si]-0.3)),ix[100]]
        prof[st]=(yy*1e7,nt,pt)
        # lateral uniformity of nt in the nitride (rows) : max/min over x in 1.05..1.95
        lat=''
        if 169 in ix:
            B=A[(r==4)&(A[:,0]>1.04)&(A[:,0]<1.96)]
            rows=np.unique(np.round(B[:,1],6)); rat=[]
            for yy0 in rows:
                v=B[np.round(B[:,1],6)==yy0,ix[169]]
                if v.max()>1e15: rat.append(v.max()/max(v.min(),1e-30))
            lat=f'lateral nt max/min (x 1.05-1.95, rows >1e15) {max(rat) if rat else 0:.2f}'
        Jm={k:(np.abs(A[r==k,ix[108]]).max()) for k in (3,4,5,6)}
        kk=np.argmax(np.abs(A[r==6,ix[108]])); xs=A[r==6][kk,0]; ys=A[r==6][kk,1]
        print(f' {st:9s}: Gauss eps*dE {lhs:+.3e} vs sheet {sheet:+.3e} C/cm2 | E_tun {Etun:+.2e} E_blk {Eblk:+.2e} V/cm | psi_s-psi_b {psis:+.3f} | '
              f'free n/p in nitride max {nn.max():.1e}/{pp.max():.1e} | max|J| blk {Jm[3]:.0e} nit {Jm[4]:.0e} tox {Jm[5]:.0e} Si {Jm[6]:.0e} (Si at x {xs:.2f} y {ys*1e3:.1f} nm) | {lat}')
    # rows where ERS has more electrons than PGM (gate-side injection during erase)
    yP,nP,_=prof['PGM']; yE,nE,pE=prof['ERS']
    more=[(a,b,c_) for a,b,c_ in zip(yP,nP,nE) if c_>b*1.01 and c_>1e15]
    print('  rows with ERS nt > PGM nt:', ' '.join(f'{a:.2f}nm {b:.1e}->{c_:.1e}' for a,b,c_ in more) if more else 'none')
    print('  PGM nt rows (tunnel side first): '+' '.join(f'{v:.1e}' for v in nP[::-1]))
    print('  ERS nt rows (tunnel side first): '+' '.join(f'{v:.1e}' for v in nE[::-1]))
    print('  ERS pt rows (tunnel side first): '+' '.join(f'{v:.1e}' for v in pE[::-1]))
