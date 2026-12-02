"""Figures for the explanation of the three deck decisions (PF off in pulses, read method, FERMIDIRAC in silicon).
Reads only logs stored under results/atlas. Run: python3 -I plot_explain.py (from this folder)."""
import os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.size': 8, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.titlesize': 9, 'axes.titleweight': 'bold', 'legend.frameon': False, 'lines.linewidth': 1.7})


def rd(p):
    return np.array([[float(x) for x in l.split()[1:]] for l in open(os.path.join(R, p)) if l.startswith('d ')])


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)


def qcol(A):
    return A[:, 19] if A.shape[1] == 20 else A[:, 13]


# ===================== 1. PF =====================
fig, axs = plt.subplots(1, 3, figsize=(14, 4.3), dpi=150, gridspec_kw={'width_ratios': [1.35, 1, 1]})
ax = axs[0]
for f, lab, col, ls in (('V4_DIAG_PF/DIAG_PF_TANOS_PGM_PFon_temp_300.log', 'PF on, usual steps (V4)', ORANGE, '--'),
                        ('V4_DIAG_PF/DIAG_PF_TANOS_PGM_PFoff_temp_300.log', 'PF off, usual steps (V4)', BLUE, '--'),
                        ('V4_DIAG_PF8/DIAG_PF8_TANOS_PGM_ON_dt1n_temp_300.log', 'PF on, 1 ns steps', ORANGE, '-'),
                        ('V4_DIAG_PF8/DIAG_PF8_TANOS_PGM_OFF_dt1n_temp_300.log', 'PF off, 1 ns steps', BLUE, '-')):
    A = rd(f); m = (A[:, 0] >= 1e-9) & (A[:, 0] <= 1.0001e-4)
    ax.loglog(A[m, 0], -qcol(A)[m], color=col, ls=ls, label=lab)
ax.set_xlim(1e-9, 1.2e-4); ax.set_ylim(1e-15, 6e-14)
ax.set_title('TANOS 300 K Program (+16 V): stored charge')
ax.set_xlabel('time (s)'); ax.set_ylabel('stored charge, -netcharge (C/um)')
ax.annotate('PF on + usual steps:\nstops rising (wrong)', xy=(3e-5, 2.23e-14), xytext=(1.5e-7, 4.0e-14), fontsize=7, color=INK,
            arrowprops=dict(arrowstyle='->', color=INK2, lw=0.8))
ax.legend(fontsize=7, loc='lower right'); style(ax)

ax = axs[1]
vals = []
for f in ('V4_DIAG_PF2/DIAG_HF_TANOS_noEmit_temp_300.log', 'V4_DIAG_PF2/DIAG_HF_TANOS_PFon_temp_300.log'):
    A = rd(f); t = A[:, 0]; dt = np.diff(np.r_[0, t]); inj = (A[:, 15] * dt).sum(); dq = -(A[-1, 19] - A[0, 19])
    vals.append((inj, dq))
x = np.arange(2); w = 0.36
b1 = ax.bar(x - w / 2, [v[0] * 1e15 for v in vals], w, color=BLUE, label='electrons injected (tunnel current x time)')
b2 = ax.bar(x + w / 2, [v[1] * 1e15 for v in vals], w, color=ORANGE, label='change of stored electrons')
for bars in (b1, b2):
    for b in bars:
        h = b.get_height(); ax.text(b.get_x() + b.get_width() / 2, h + (3 if h >= 0 else -9), f'{h:.1f}', ha='center', fontsize=7, color=INK)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(x); ax.set_xticklabels(['PF off', 'PF on'])
ax.set_ylabel('charge (1e-15 C/um)'); ax.set_ylim(-15, 165)
ax.set_title('+12 V for 10 ms after Program (TANOS 300 K)')
ax.legend(fontsize=6.5, loc='upper left'); style(ax)

ax = axs[2]
dts = ['< 1 ns', '1-10 ns', '10-100 ns', '0.1-1 us', '1-10 us', '> 10 us']
kept = [0.999, 0.997, 0.975, 0.745, 0.006, 0.0]
ax.bar(range(6), kept, color=ORANGE, width=0.6)
for i, k in enumerate(kept):
    ax.text(i, k + 0.02, f'{k:.3f}' if k else '~0', ha='center', fontsize=7, color=INK)
ax.set_xticks(range(6)); ax.set_xticklabels(dts, rotation=20)
ax.set_ylim(0, 1.12); ax.set_xlabel('time step dt'); ax.set_ylabel('fraction of injected electrons kept')
ax.set_title('PF on: kept fraction vs time step (+12 V)'); style(ax)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'fig_PF_why_off.png')); plt.close(fig)

# ===================== 2. read method =====================
fig, axs = plt.subplots(1, 3, figsize=(14, 4.3), dpi=150)
ax = axs[0]
for f, lab, col, ls in (('V3_77K_SONOS_Ctest/TESTC1_ERS_temp_77.log', 'stack as semiconductor (old way)', ORANGE, '-'),
                        ('V3_77K_SONOS_Ctest/TESTC2_ERS_temp_77.log', 'stack as insulator (new way)', BLUE, '-')):
    A = rd(f); ax.semilogy(A[:, 0], np.maximum(np.abs(A[:, 8]), 1e-30), color=col, ls=ls, label=lab)
ax.axhline(1e-9, color=INK2, lw=0.8, ls=':')
ax.set_ylim(1e-30, 1e-2); ax.set_title('77 K ERS state, same saved .str, two read ways')
ax.set_xlabel('Vg (V)'); ax.set_ylabel('|Id| (A/um)')
ax.text(2.6, 1e-20, 'old way: channel never turns on\n(false solution)', fontsize=7, color=ORANGE)
ax.legend(fontsize=7, loc='lower right'); style(ax)

ax = axs[1]
for f, lab, col, ls, mk in (('V3_300K_SONOS_check/orig_SONOS_PGM_300K.log', 'team original deck', INK2, '-', None),
                            ('V3_300K_SONOS_static/STATIC_SONOS_PGM_temp_300.log', 'new read (separate run, insulator stack)', BLUE, '--', 'o'),
                            ('V4_SONOS_300K/SONOS_PGM_temp_300.log', 'V4 read (switch inside the same run)', ORANGE, '-', None)):
    A = rd(f); ax.semilogy(A[:, 0], np.abs(A[:, 8]), color=col, ls=ls, marker=mk, ms=2.5, markevery=3, label=lab)
ax.axhline(1e-9, color=INK2, lw=0.8, ls=':')
ax.set_ylim(1e-14, 1e-3); ax.set_title('300 K PGM state, same trapped charge')
ax.set_xlabel('Vg (V)'); ax.set_ylabel('|Id| (A/um)')
ax.text(4.3, 1e-12, 'V4: whole curve +0.40 V\n(charge counted twice)', fontsize=7, color=ORANGE)
ax.legend(fontsize=6.5, loc='center right'); style(ax)

ax = axs[2]
A = rd('V3_300K_SONOS_check/orig_SONOS_PGM_300K.log'); ax.semilogy(A[:, 0], np.abs(A[:, 8]), color=INK2, label='static read (team original)')
B = rd('V3_300K_SONOS_check/V3_TREAD_PGM_300K.log'); m = B[:, 1] > 1.0
ax.semilogy(B[m, 1], np.abs(B[m, 9]), color=ORANGE, label='transient read (gate swept 10 V/us)')
ax.axhline(1e-9, color=INK2, lw=0.8, ls=':'); ax.text(1.2, 1.5e-9, '1e-9 A (team VT current)', fontsize=7, color=INK2)
ax.set_ylim(1e-14, 1e-3); ax.set_title('300 K PGM state: transient read vs static read')
ax.set_xlabel('Vg (V)'); ax.set_ylabel('|Id| (A/um)')
ax.text(1.2, 1e-11, 'transient read: floor ~1e-9 A\n(gate charging current) -> 1e-9 A VT impossible', fontsize=7, color=ORANGE)
ax.legend(fontsize=7, loc='lower right'); style(ax)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'fig_read_method.png')); plt.close(fig)

# ===================== 3. FERMIDIRAC =====================
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=150)
ax = axs[0]
for f, lab, col, ls in (('V4_DIAG_INJ/DIAG_INJ_SONOS_PGM10ns_temp_300.log', '300 K, no FD', ORANGE, '--'),
                        ('V4_DIAG_INJ/DIAG_INJ_SONOS_PGM10ns_temp_77.log', '77 K, no FD', BLUE, '--'),
                        ('V4_DIAG_FD/DIAG_FD_SONOS_PGM10ns_temp_300.log', '300 K, FD in Si', ORANGE, '-'),
                        ('V4_DIAG_FD/DIAG_FD_SONOS_PGM10ns_temp_77.log', '77 K, FD in Si', BLUE, '-')):
    A = rd(f); m = A[:, 0] >= 1e-9
    ax.semilogy(A[m, 0] * 1e9, A[m, 15], color=col, ls=ls, label=lab)
ax.set_xlim(1, 10); ax.set_ylim(1e-10, 1e-8); ax.set_title('SONOS Program +16 V: channel -> nitride electron current')
ax.set_xlabel('time (ns)'); ax.set_ylabel('tunnel-oxide electron current (A/um)')
ax.text(3.2, 1.7e-10, 'no FD: 77 K is 6x lower than 300 K', fontsize=7, color=BLUE)
ax.text(3.2, 4.4e-9, 'FD: 77 K about equal (1.1x 300 K)', fontsize=7, color=INK)
ax.legend(fontsize=7, loc='center right'); style(ax)

ax = axs[1]
for f, lab, col, ls in (('V4_SONOS_300K/SONOS_TRNS_PGM_temp_300.log', '300 K, no FD (V4)', ORANGE, '--'),
                        ('V4_SONOS_77K/SONOS_TRNS_PGM_temp_77.log', '77 K, no FD (V4)', BLUE, '--'),
                        ('V5_run2/SONOS_TRNS_PGM_temp_300.log', '300 K, FD (V5)', ORANGE, '-'),
                        ('V5_run2/SONOS_TRNS_PGM_temp_77.log', '77 K, FD (V5)', BLUE, '-')):
    A = rd(f); m = (A[:, 0] >= 1e-9) & (A[:, 0] <= 1.0001e-4)
    ax.loglog(A[m, 0], -qcol(A)[m], color=col, ls=ls, label=lab)
ax.set_xlim(1e-9, 1.2e-4); ax.set_ylim(1e-18, 3e-14)
ax.set_title('SONOS Program +16 V, 100 us: stored charge')
ax.set_xlabel('time (s)'); ax.set_ylabel('stored charge, -netcharge (C/um)')
ax.legend(fontsize=7, loc='lower right'); style(ax)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'fig_FD_why.png')); plt.close(fig)
print('ok')
