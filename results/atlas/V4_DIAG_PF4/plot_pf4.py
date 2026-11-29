"""Figure for DIAG_PF4 (TANOS 300 K, +12 V hold after the V4 Program state).
Usage: python3 plot_pf4.py <dir with DIAG_HF PFon/noEmit .str+.log> <dir with DIAG_HF4 B1/B3 .str> <out.png>
Logs of B1/B3 are read from this folder; PFon/noEmit logs from ../V4_DIAG_PF2."""
import sys, glob, os
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from strlib import load
P2, P4, OUT = sys.argv[1:4]
C = {'PFon': '#257de0', 'noEmit': '#f47230', 'B1': '#00b894', 'B3': '#f2a600'}
LS = {'PFon': '-', 'noEmit': '--', 'B1': '-.', 'B3': ':'}
MK = {'PFon': 'o', 'noEmit': 's', 'B1': '^', 'B3': 'D'}
LAB = {'PFon': 'PF on (all rows)', 'noEmit': 'PF off (no emission)', 'B1': 'B1: PF off in top row', 'B3': 'B3: PF off in top 5 rows'}
logs = {'PFon': H + '/../V4_DIAG_PF2/DIAG_HF_TANOS_PFon_temp_300.log', 'noEmit': H + '/../V4_DIAG_PF2/DIAG_HF_TANOS_noEmit_temp_300.log',
        'B1': H + '/DIAG_HF4_TANOS_B1_temp_300.log', 'B3': H + '/DIAG_HF4_TANOS_B3_temp_300.log'}
strs = {'PFon': P2 + '/DIAG_HF_TANOS_10ms_PFon_*.str', 'noEmit': P2 + '/DIAG_HF_TANOS_10ms_noEmit_*.str',
        'B1': P4 + '/DIAG_HF4_TANOS_10ms_B1_*.str', 'B3': P4 + '/DIAG_HF4_TANOS_10ms_B3_*.str'}
rd = lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p, errors='ignore') if l.startswith('d ')])
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
fig, ax = plt.subplots(1, 3, figsize=(13.5, 4.4))
for k in C:
    A = rd(logs[k]); t = A[:, 0]; m = t >= 1e-9
    ax[0].semilogx(t[m], -A[m, 19] * 1e14, color=C[k], ls=LS[k], lw=2, label=LAB[k])
    ax[0].annotate(k, (t[m][-1], -A[m, 19][-1] * 1e14), xytext=(4, 0), textcoords='offset points', va='center', fontsize=8, color='#333333')
    cod, S = load(glob.glob(strs[k])[0]); ix = {c: 3 + i for i, c in enumerate(cod)}
    B = S[(np.abs(S[:, 0] - 1.5) < 1e-9) & (S[:, ix[513]] == 4)]; B = B[np.argsort(B[:, 1])]
    y = -B[:, 1] * 1e3          # nm below the gate-side Al2O3 interface reference (y = 0 at the channel); 10 = Al2O3 side, 3 = tunnel side
    ax[1].plot(y, B[:, ix[169]], color=C[k], ls=LS[k], marker=MK[k], ms=4, lw=1.6, label=LAB[k])
    ax[2].semilogy(y, np.abs(B[:, ix[224]]), color=C[k], ls=LS[k], marker=MK[k], ms=4, lw=1.6, label=LAB[k])
ax[0].set_xlabel('time at +12 V (s)'); ax[0].set_ylabel('stored electron charge  -netcharge (1e-14 C/um)')
ax[0].set_title('(a) stored charge during the +12 V hold', loc='left')
ax[1].axhline(5e19, color='#999999', lw=0.8, ls=':'); ax[1].text(9.9, 5.1e19, 'trap density 5e19', ha='right', fontsize=8, color='#666666')
ax[1].set_xlabel('distance from channel (nm): 3 = tunnel side, 10 = Al2O3 side'); ax[1].set_ylabel('trapped electrons nt (cm^-3)')
ax[1].set_title('(b) trapped electrons at 10 ms (x = 1.5 um)', loc='left')
ax[2].set_xlabel('distance from channel (nm): 3 = tunnel side, 10 = Al2O3 side'); ax[2].set_ylabel('nitride conduction-band electron current |Jn_y| (A/cm2)')
ax[2].set_title('(c) electron current toward the Al2O3 at 10 ms', loc='left')
ax[2].set_ylim(1e-10, 1e-2)
for a in ax:
    a.grid(True, which='major', color='#e6e6e6', lw=0.6)
ax[0].legend(fontsize=8, frameon=False, loc='upper left')
fig.tight_layout(); fig.savefig(OUT, dpi=150)
