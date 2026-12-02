"""Program netcharge, SONOS vs TANS, 300 K vs 77 K (V5 run 2 logs). Run: python3 -I plot_sonos_tans_pgm.py (from this folder)."""
import os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'V5_run2')
OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE = '#257de0', '#f47230'
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.family': ['DejaVu Sans', 'WenQuanYi Zen Hei'], 'font.size': 8, 'axes.edgecolor': INK2, 'axes.labelcolor': INK,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.titlesize': 9, 'axes.titleweight': 'bold',
                     'legend.frameon': False, 'lines.linewidth': 1.7})


def rd(dev, T):
    A = np.array([[float(x) for x in l.split()[1:]] for l in open(os.path.join(R, f'{dev}_TRNS_PGM_temp_{T}.log')) if l.startswith('d ')])
    m = (A[:, 0] >= 1e-10) & (A[:, 0] <= 1e-4)
    return A[m, 0], -A[m, 19]


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)


D = {(d, T): rd(d, T) for d in ('SONOS', 'TANS') for T in (300, 77)}
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.6), dpi=200)

ax = axs[0]
for d, ls in (('SONOS', '-'), ('TANS', '--')):
    for T, c in ((300, BLUE), (77, ORANGE)):
        t, q = D[d, T]
        ax.loglog(t, q, ls, color=c, label=f'{d} {T} K')
ax.set_xlim(1e-10, 1e-4); ax.set_ylim(1e-19, 1e-13)
ax.set_xlabel('time (s)'); ax.set_ylabel('저장된 전자 전하  -netcharge (C/um)')
ax.set_title('(a) Program 중 저장 전하')
ax.text(1.3e-9, 4.5e-14, 'TANS: 1~3 ns 만에 대부분 채움', color=INK, fontsize=7.5)
ax.text(1.2e-8, 2e-17, 'SONOS: 100 us 내내 천천히 증가', color=INK, fontsize=7.5)
ax.legend(fontsize=7, loc='lower right'); style(ax)

ax = axs[1]
for d, ls in (('SONOS', '-'), ('TANS', '--')):
    t3, q3 = D[d, 300]; t7, q7 = D[d, 77]
    tt = np.logspace(-9, -4, 300)
    ax.semilogx(tt, np.interp(tt, t7, q7) / np.interp(tt, t3, q3), ls, color=INK, label=d)
ax.axhline(1, color=INK2, lw=0.8)
ax.axvspan(1e-8, 1e-4, color='#d9e8fa', alpha=0.6, lw=0)
ax.text(1.2e-8, 1.21, 'TANS: 열에너지가 있어야 들어가는 구간\n(nitride 자리가 Si 전자보다 높음)', fontsize=7, color=INK, va='top')
ax.text(1.5e-6, 1.02, '↑ 77 K가 더 많음', fontsize=7.5, color=ORANGE)
ax.text(1.5e-6, 0.97, '↓ 300 K가 더 많음', fontsize=7.5, color=BLUE)
ax.set_xlim(1e-9, 1e-4); ax.set_ylim(0.7, 1.22)
ax.set_xlabel('time (s)'); ax.set_ylabel('Q(77 K) / Q(300 K)')
ax.set_title('(b) 77 K / 300 K 전하 비율')
ax.legend(fontsize=7, loc='lower left'); style(ax)

fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig_SONOS_TANS_pgm.png'))
