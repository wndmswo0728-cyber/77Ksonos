import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
def ld(p):
    a=np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])
    off=1 if a.shape[1]==14 else 0
    vg,vd,idr=a[:,off],a[:,off+6],a[:,off+8]
    k=vd>=0.99*vd.max(); return vg[k], np.abs(idr[k])
D='results/atlas/V3_77K_SONOS_Btest/'
fig,ax=plt.subplots(figsize=(7,4.6),dpi=150)
for p,lab,c in [('results/atlas/77fix_SONOS/SONOS_initial.log','fresh (static read)','#4a4a4a'),
                (D+'TREAD_ERS_temp_77.log','ERS, transient read (V3 TREAD_ERS)','#e07b39'),
                (D+'TESTBb_ERS_temp_77.log','ERS, static read (TEST Bb)','#2a6fdb')]:
    vg,i=ld(p); ax.semilogy(vg,i,color=c,lw=2,label=lab)
ax.axhline(1e-9,color='#999999',lw=1,ls='--'); ax.text(5.1,1.5e-9,'1e-9 A',color='#666666',fontsize=8)
ax.set_xlim(-0.1,6); ax.set_ylim(1e-36,1e-2); ax.set_xlabel('Vg (V)'); ax.set_ylabel('|Id| at VD = 0.1 V (A), raw drain current')
ax.set_title('SONOS 77 K Erase state: transient read vs static read (TEST Bb)',fontsize=10)
ax.grid(True,which='major',color='#e6e6e6',lw=0.6); ax.legend(fontsize=8,frameon=False,loc='lower right')
for s in ('top','right'): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(D+'Btest_vs_transient_77K_ERS.png')
