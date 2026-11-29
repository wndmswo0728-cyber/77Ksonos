import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
def ld(f):
    a=np.array([[float(x) for x in l.split()[1:]] for l in open(f) if l.startswith('d ')]); return a[:,0],a[:,13]
C={'SONOS':'#2a6fdb','TANOS':'#e07b39'}; L={300:'-',77:'--'}
fig,axs=plt.subplots(1,2,figsize=(11,4.3),dpi=140)
for dev in ('SONOS','TANOS'):
    for T in (300,77):
        t,q=ld(f'results/atlas/V4_{dev}_{T}K/{dev}_TRNS_PGM_temp_{T}.log'); m=(t>1e-10)&(t<=1.0001e-4)
        axs[0].loglog(t[m],-q[m],color=C[dev],ls=L[T],lw=1.8,label=f'{dev} {T} K')
        t,q=ld(f'results/atlas/V4_{dev}_{T}K/{dev}_TRNS_ERS_temp_{T}.log'); m=(t>1e-10)&(t<=5.0001e-4)
        axs[1].semilogx(t[m],q[m]/q[np.argmax(m)],color=C[dev],ls=L[T],lw=1.8,label=f'{dev} {T} K')
axs[0].set_title('Program (+16 V): stored charge vs time',fontsize=10); axs[0].set_ylabel('-netcharge (C/um)'); axs[0].set_xlabel('time (s)')
axs[1].set_title('Erase (-12 V): charge left / charge at start',fontsize=10); axs[1].set_ylabel('fraction'); axs[1].set_xlabel('time (s)')
axs[1].axhline(0,color='#999999',lw=0.8,ls=':')
for a in axs:
    a.grid(True,which='major',color='#e6e6e6',lw=0.6); a.legend(fontsize=8,frameon=False)
    for s in ('top','right'): a.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig('results/atlas/V4_kinetics.png')
