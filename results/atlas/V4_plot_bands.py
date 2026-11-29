import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
S='/tmp/claude-0/-home-user/07dd8342-f0f9-5714-b7d0-2b1394eb4fa5/scratchpad'
out=np.load(S+'/cuts.npy',allow_pickle=True).item()
C={'initial':'#4a4a4a','PGM':'#d1495b','ERS':'#2a6fdb'}
cases=[('SONOS',300),('SONOS',77),('TANOS',300),('TANOS',77)]
fig,axs=plt.subplots(4,2,figsize=(11,13),dpi=140)
for r,(dev,T) in enumerate(cases):
    ax=axs[r,0]
    for st in ('initial','PGM','ERS'):
        c=out[(dev,T,st)]; m=(c['reg']>=3)&(c['y']<=0.02)
        y=c['y'][m]*1000; o=np.argsort(y,kind='stable')
        ax.plot(y[o],c['Ec'][m][o],color=C[st],lw=1.6,label=f'{st} Ec')
        ax.plot(y[o],c['Ev'][m][o],color=C[st],lw=1.6,ls='--',label=f'{st} Ev')
    ax.axhline(0,color='#999999',lw=0.8,ls=':'); ax.text(14,0.15,'E_F (0 V)',fontsize=7,color='#666666')
    for yb in (-10,-3,0): ax.axvline(yb,color='#cccccc',lw=0.8)
    ax.set_title(f'{dev} {T} K: band diagram at x = 1.5 um, 0 V',fontsize=9)
    ax.set_xlabel('y (nm)  [blocking | nitride | tunnel ox | Si]',fontsize=8); ax.set_ylabel('energy (eV)',fontsize=8)
    ax.set_xlim(-18,20); ax.tick_params(labelsize=7)
    if r==0: ax.legend(fontsize=6,ncol=3,frameon=False,loc='lower left')
    ax=axs[r,1]
    for st in ('PGM','ERS'):
        c=out[(dev,T,st)]; m=c['reg']==4
        y=c['y'][m]*1000; o=np.argsort(y,kind='stable')
        ax.semilogy(y[o],np.clip(c['nt'][m][o],1e8,None),color=C[st],lw=1.8,marker='o',ms=3,label=f'{st} trapped e')
        ax.semilogy(y[o],np.clip(c['pt'][m][o],1e8,None),color=C[st],lw=1.4,ls='--',marker='x',ms=3,label=f'{st} trapped h')
    ax.axhline(5e19,color='#999999',lw=0.8,ls=':'); ax.text(-9.9,6e19,'NT.N 5e19',fontsize=7,color='#666666')
    ax.axhline(1e19,color='#bbbbbb',lw=0.8,ls=':'); ax.text(-9.9,1.2e19,'NT.P 1e19',fontsize=7,color='#888888')
    ax.set_ylim(1e8,2e20); ax.set_xlim(-10.2,-2.8)
    ax.set_title(f'{dev} {T} K: trapped charge in the nitride, x = 1.5 um',fontsize=9)
    ax.set_xlabel('y (nm)  [blocking side -10 ... tunnel side -3]',fontsize=8); ax.set_ylabel('cm^-3',fontsize=8); ax.tick_params(labelsize=7)
    if r==0: ax.legend(fontsize=6,frameon=False,loc='lower right')
    for a in axs[r]:
        for s in ('top','right'): a.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig('/home/user/77Ksonos/results/atlas/V4_bands_trapped.png')
