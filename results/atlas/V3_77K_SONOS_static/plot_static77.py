import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
def ld(p):
    a=np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])
    vg,vd,idr=a[:,0],a[:,6],a[:,8]
    k=vd>=0.99*vd.max(); return vg[k], np.abs(idr[k])
D='results/atlas/V3_77K_SONOS_static/'
fig,ax=plt.subplots(figsize=(7,4.6),dpi=150)
for st,lab,c in [('initial','initial','#4a4a4a'),('PGM','PGM','#d1495b'),('ERS','ERS','#2a6fdb')]:
    vg,i=ld(D+f'STATIC_SONOS_{st}_temp_77.log'); ax.semilogy(vg,i,color=c,lw=2,label=lab)
ax.axhline(1e-9,color='#999999',lw=1,ls='--'); ax.text(7.2,1.5e-9,'1e-9 A',color='#666666',fontsize=8)
ax.set_xlim(-2.1,8.1); ax.set_ylim(1e-36,1e-2); ax.set_xlabel('Vg (V)'); ax.set_ylabel('|Id| at VD = 0.1 V (A)')
ax.set_title('SONOS 77 K static reads (SONOS_READ_77K.in, original read ranges)',fontsize=10)
ax.grid(True,which='major',color='#e6e6e6',lw=0.6); ax.legend(fontsize=8,frameon=False,loc='lower right')
for s in ('top','right'): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(D+'static_reads_77K.png')
