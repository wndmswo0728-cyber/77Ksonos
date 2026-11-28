import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
def ld(p):
    a=np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])
    return a[:,0], np.abs(a[:,8])
C={'initial':'#4a4a4a','PGM':'#d1495b','ERS':'#2a6fdb'}
fig,axs=plt.subplots(1,2,figsize=(11,4.6),dpi=150,sharey=True)
for ax,T in zip(axs,(300,77)):
    for st in ('initial','PGM','ERS'):
        vg,i=ld(f'results/atlas/V3_{T}K_SONOS_static/STATIC_SONOS_{st}_temp_{T}.log')
        ax.semilogy(vg,i,color=C[st],lw=2,label=f'{st} (SONOS_READ_{T}K)')
        if T==300:
            vo,io=ld(f'results/atlas/V3_300K_SONOS_check/orig_SONOS_{st}_300K.log')
            ax.semilogy(vo,io,'o',color=C[st],ms=3.5,mfc='none',mew=0.8,label=f'{st} (team original)')
    ax.axhline(1e-9,color='#999999',lw=1,ls='--'); ax.text(6.3,1.6e-9,'1e-9 A',color='#666666',fontsize=8)
    ax.set_xlim(-2.1,8.1); ax.set_ylim(1e-36,1e-2); ax.set_xlabel('Vg (V)')
    ax.set_title(f'SONOS {T} K',fontsize=10)
    ax.grid(True,which='major',color='#e6e6e6',lw=0.6); ax.legend(fontsize=7,frameon=False,loc='lower right')
    for s in ('top','right'): ax.spines[s].set_visible(False)
axs[0].set_ylabel('|Id| at VD = 0.1 V (A)')
fig.suptitle('Static reads, same read deck at both temperatures (only set temp differs)',fontsize=10)
fig.tight_layout(); fig.savefig('results/atlas/V3_300K_SONOS_static/static_reads_300K_vs_77K.png')
