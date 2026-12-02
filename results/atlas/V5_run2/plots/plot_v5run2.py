"""TonyPlot-style figures of the V5 run 2 results (SONOS 300/77 K, TANOS 300 K, TANS 300 K).
Usage: python3 -I plot_v5run2.py <dir with the uploaded run folders>  (reads .str from there, logs from ../)
Figures: fig1_IdVg, fig2_netcharge, fig3_trapped_map, fig4_trapped_cut, fig5_band, fig6_current_map (PNG, this folder)."""
import sys, os, glob, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib.colors import LogNorm, LinearSegmentedColormap

UP = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(HERE, '..')
RUNS = [('SONOS', 300, 'v5b_0748cf2d-300_1/300_1'), ('SONOS', 77, 'v5b_fb23cf9a-77_1/77_1'),
        ('TANOS', 300, 'v5b_6dc0a897-300_1/300_1'), ('TANS', 300, 'v5b_c9bac184-300/300')]
# categorical slots 1-3 (validated): states and devices
C3 = ['#257de0', '#f47230', '#00b894']
STC = {'initial': C3[0], 'PGM': C3[1], 'ERS': C3[2], 'PGM_pulse': C3[1], 'ERS_pulse': C3[2]}
DEVC = {'SONOS': C3[0], 'TANOS': C3[1], 'TANS': C3[2]}
INK, INK2, GRID, GRAY = '#191919', '#666666', '#e6e6e6', '#efefef'
BLUES = LinearSegmentedColormap.from_list('blue_seq', ['#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e'])
REGNAME = {3: 'blocking', 4: 'nitride', 5: 'tunnel ox', 6: 'Si', 7: 'gate'}
plt.rcParams.update({'font.size': 8, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.titlesize': 9, 'axes.titleweight': 'bold', 'legend.frameon': False, 'lines.linewidth': 1.6})


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)


def rd(p):
    return np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])


def load_str(p):
    C, N, T, codes = {}, {}, [], None
    for l in open(p, errors='ignore'):
        t = l[:2]
        if t == 'c ':
            a = l.split(); C[int(a[1])] = (float(a[2]), float(a[3]))
        elif t == 's ':
            codes = [int(x) for x in l.split()[2:]]
        elif t == 'n ':
            a = l.split(); v = np.array([float(x) for x in a[3:]]); N[(int(a[1]) + 1, int(round(v[0])))] = v
        elif t == 't ':
            a = l.split(); T.append((int(a[2]), int(a[3]), int(a[4]), int(a[5])))
    return C, N, T, {c: i for i, c in enumerate(codes)}


def region_tri(S, reg, code, floor=None):
    C, N, T, ix = S
    tris = [t[1:] for t in T if t[0] == reg]
    ids = sorted({c for tr in tris for c in tr})
    loc = {c: i for i, c in enumerate(ids)}
    x = np.array([C[c][0] for c in ids]); y = np.array([C[c][1] for c in ids]) * 1e3
    v = np.array([N[(c, reg)][ix[code]] if code in ix else 0.0 for c in ids])
    if floor is not None:
        v = np.maximum(np.abs(v), floor)
    return mtri.Triangulation(x, y, [[loc[a], loc[b], loc[c]] for a, b, c in tris]), v


def cut(S, code, x0=1.5):
    C, N, T, ix = S
    out = []
    for (cid, reg), v in N.items():
        x, y = C[cid]
        if abs(x - x0) < 1e-6 and reg in (3, 4, 5, 6, 7):
            out.append((y * 1e3, reg, v[ix[code]] if code in ix else np.nan))
    order = {7: 0, 3: 1, 4: 2, 5: 3, 6: 4}
    out.sort(key=lambda r: (r[0], order[r[1]]))
    return np.array(out)


def strf(dev, T, base, st):
    return load_str(glob.glob(os.path.join(UP, base, f'{dev}_{st}_nt_*.str'))[0])


def vt9(L):
    vg, i = L[:, 0], np.abs(L[:, 8]); k = np.where((i[:-1] < 1e-9) & (i[1:] >= 1e-9))[0][0]
    return vg[k] + (np.log10(1e-9) - np.log10(i[k])) / (np.log10(i[k + 1]) - np.log10(i[k])) * (vg[k + 1] - vg[k])


def shade_layers(ax, dev, vertical=True):
    tox = 1.0 if dev == 'TANS' else 3.0
    b = [(-tox - 15, -tox - 7, 'blocking'), (-tox - 7, -tox, 'nitride'), (-tox, 0, 'tunnel ox')]
    for a, c, name in b:
        ax.axvspan(a, c, color=GRAY if name != 'nitride' else '#f6f6f6', zorder=0)
        ax.text((a + c) / 2, 1.0, name, transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=6.5, color=INK2)


# ---------------- fig1: Id-Vg ----------------
fig, axs = plt.subplots(2, 2, figsize=(10, 7), dpi=150)
for ax, (dev, T, base) in zip(axs.flat, RUNS):
    for st in ('initial', 'PGM', 'ERS'):
        L = rd(os.path.join(LOGS, f'{dev}_{st}_temp_{T}.log'))
        ax.semilogy(L[:, 0], np.abs(L[:, 8]), color=STC[st], label=f'{st}  (VT {vt9(L):.2f} V)')
    ax.axhline(1e-9, color=INK2, lw=0.8, ls=':'); ax.text(ax.get_xlim()[0], 1.4e-9, ' 1e-9 A', fontsize=6.5, color=INK2)
    ax.set_ylim(1e-14 if T == 300 else 1e-20, 1e-3)
    ax.set_title(f'{dev} {T} K: Id-Vg (VD = 0.1 V)'); ax.set_xlabel('Vg (V)'); ax.set_ylabel('|Id| (A/um)')
    ax.legend(fontsize=7, loc='lower right'); style(ax)
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'fig1_IdVg.png')); plt.close(fig)

# ---------------- fig2: netcharge vs time ----------------
fig, axs = plt.subplots(1, 2, figsize=(10, 4), dpi=150)
for dev, T, base in RUNS:
    ls = '-' if T == 300 else '--'
    A = rd(os.path.join(LOGS, f'{dev}_TRNS_PGM_temp_{T}.log')); m = A[:, 0] <= 1.0000001e-4
    axs[0].loglog(A[m, 0], -A[m, 19], color=DEVC[dev], ls=ls, label=f'{dev} {T} K')
    B = rd(os.path.join(LOGS, f'{dev}_TRNS_ERS_temp_{T}.log')); t0 = B[0, 0] - 1e-12; tr = B[:, 0] - t0; m = tr <= 5.0000001e-4
    axs[1].semilogx(tr[m], B[m, 19], color=DEVC[dev], ls=ls, label=f'{dev} {T} K')
axs[0].set_ylim(1e-20, 2e-13); axs[0].set_title('Program (+16 V, 100 us): stored charge'); axs[0].set_xlabel('time (s)'); axs[0].set_ylabel('-netcharge (C/um)')
axs[1].set_title('Erase (-12 V, 500 us): netcharge'); axs[1].set_xlabel('time from Erase start (s)'); axs[1].set_ylabel('netcharge (C/um)')
axs[1].axhline(0, color=INK2, lw=0.8, ls=':')
for a in axs:
    a.legend(fontsize=7); style(a)
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'fig2_netcharge.png')); plt.close(fig)

# load all .str once
STR = {}
for dev, T, base in RUNS:
    for st in ('initial', 'PGM', 'ERS', 'PGM_pulse', 'ERS_pulse'):
        STR[(dev, T, st)] = strf(dev, T, base, st)

# ---------------- fig3: trapped electron maps ----------------
fig, axs = plt.subplots(4, 2, figsize=(11, 9), dpi=150, sharex=True)
norm = LogNorm(1e14, 5e19)
for r, (dev, T, base) in enumerate(RUNS):
    for c, st in enumerate(('PGM', 'ERS')):
        ax = axs[r, c]; S = STR[(dev, T, st)]
        for reg in (3, 5):
            tr, v = region_tri(S, reg, 100)
            ax.tripcolor(tr, np.zeros_like(v), cmap=LinearSegmentedColormap.from_list('g', [GRAY, GRAY]), shading='flat')
        tr, v = region_tri(S, 4, 169, floor=1e14)
        pc = ax.tripcolor(tr, v, cmap=BLUES, norm=norm, shading='gouraud')
        tox = 1.0 if dev == 'TANS' else 3.0
        for yb in (-tox - 15, -tox - 7, -tox, 0):
            ax.axhline(yb, color=INK2, lw=0.5)
        ax.set_xlim(0.95, 2.05); ax.set_ylim(2, -tox - 15.5)
        ax.set_title(f'{dev} {T} K  {st} (0 V): trapped electrons'); ax.set_ylabel('y (nm)')
        ax.text(2.04, -tox - 3.5, 'nitride', ha='right', va='center', fontsize=6.5, color=INK)
        ax.text(2.04, -tox - 11, 'blocking', ha='right', va='center', fontsize=6.5, color=INK2)
        style(ax); ax.grid(False)
for ax in axs[-1]:
    ax.set_xlabel('x (um)  [gate from 1.0 to 2.0 um]')
cb = fig.colorbar(pc, ax=axs, shrink=0.6, pad=0.02); cb.set_label('trapped electron concentration (cm^-3)')
fig.savefig(os.path.join(HERE, 'fig3_trapped_map.png'), bbox_inches='tight'); plt.close(fig)

# ---------------- fig4: trapped electron cut at x = 1.5 um ----------------
fig, axs = plt.subplots(2, 2, figsize=(10, 7), dpi=150)
for ax, (dev, T, base) in zip(axs.flat, RUNS):
    for st in ('PGM_pulse', 'PGM', 'ERS'):
        d = cut(STR[(dev, T, st)], 169); m = d[:, 1] == 4
        ax.semilogy(d[m, 0], np.maximum(d[m, 2], 1e10), color={'PGM_pulse': C3[0], 'PGM': C3[1], 'ERS': C3[2]}[st], marker='o', ms=2.5,
                    ls='--' if st == 'PGM_pulse' else '-', label={'PGM_pulse': 'end of Program pulse (+16 V)', 'PGM': 'PGM (0 V, 1 us later)', 'ERS': 'ERS (0 V)'}[st])
    tox = 1.0 if dev == 'TANS' else 3.0
    ax.axhline(5e19, color=INK2, lw=0.8, ls=':'); ax.text(-tox - 5.5, 7e19, 'trap density 5e19', fontsize=6.5, color=INK2)
    ax.set_xlim(-tox - 7.2, -tox + 0.2); ax.set_ylim(1e10, 3e20)
    ax.set_title(f'{dev} {T} K: trapped electrons at x = 1.5 um'); ax.set_xlabel('y (nm)  [blocking side ... tunnel side]'); ax.set_ylabel('cm^-3')
    style(ax)
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc='upper center', ncol=3, fontsize=8, title='blue = end of the +16 V pulse (hidden under orange where equal)', title_fontsize=7)
fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(os.path.join(HERE, 'fig4_trapped_cut.png')); plt.close(fig)

# ---------------- fig5: energy band at x = 1.5 um ----------------
fig, axs = plt.subplots(4, 2, figsize=(11, 12), dpi=150)
for r, (dev, T, base) in enumerate(RUNS):
    tox = 1.0 if dev == 'TANS' else 3.0
    for c, sts in enumerate((('initial', 'PGM', 'ERS'), ('PGM_pulse', 'ERS_pulse'))):
        ax = axs[r, c]
        for st in sts:
            for code, ls, nm in ((114, '-', 'Ec'), (113, '--', 'Ev')):
                d = cut(STR[(dev, T, st)], code)
                m = (d[:, 0] >= -tox - 15) & (d[:, 0] <= 20)
                ax.plot(d[m, 0], d[m, 2], color=STC[st], ls=ls, lw=1.4)
        shade_layers(ax, dev)
        ax.axhline(0, color=INK2, lw=0.6, ls=':')
        ax.set_xlim(-tox - 15, 20)
        ttl = '0 V states' if c == 0 else 'end of the pulses (+16 V / -12 V)'
        ax.set_title(f'{dev} {T} K: band diagram at x = 1.5 um, {ttl}', pad=12); ax.set_xlabel('y (nm)  [gate side ... Si]'); ax.set_ylabel('energy (eV)')
        from matplotlib.lines import Line2D
        hs = [Line2D([], [], color=STC[st], lw=1.6, label=st) for st in sts] + \
             [Line2D([], [], color=INK2, lw=1.2, ls='-', label='Ec'), Line2D([], [], color=INK2, lw=1.2, ls='--', label='Ev')]
        ax.legend(handles=hs, fontsize=6.5, loc='lower right' if c == 1 else 'upper right'); style(ax)
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'fig5_band.png')); plt.close(fig)

# ---------------- fig6: current density maps at the end of the pulses ----------------
fig, axs = plt.subplots(4, 2, figsize=(11, 9), dpi=150, sharex=True)
normj = LogNorm(1e-8, 1e1)
for r, (dev, T, base) in enumerate(RUNS):
    tox = 1.0 if dev == 'TANS' else 3.0
    for c, st in enumerate(('PGM_pulse', 'ERS_pulse')):
        ax = axs[r, c]; S = STR[(dev, T, st)]
        for reg in (3, 4, 5, 6):
            tr, v = region_tri(S, reg, 108, floor=1e-30)
            pc = ax.tripcolor(tr, v, cmap=BLUES, norm=normj, shading='gouraud')
        for yb in (-tox - 15, -tox - 7, -tox, 0):
            ax.axhline(yb, color=INK2, lw=0.5)
        ax.set_xlim(0.9, 2.1); ax.set_ylim(15, -tox - 15.5)
        ax.set_title(f'{dev} {T} K  {"Program +16 V" if c == 0 else "Erase -12 V"} end: |J| total'); ax.set_ylabel('y (nm)')
        for yy, nm in ((-tox - 11, 'blocking'), (-tox - 3.5, 'nitride'), (-tox / 2, 'tunnel ox'), (8, 'Si')):
            ax.text(2.09, yy, nm, ha='right', va='center', fontsize=6.5, color=INK)
        style(ax); ax.grid(False)
for ax in axs[-1]:
    ax.set_xlabel('x (um)')
cb = fig.colorbar(pc, ax=axs, shrink=0.6, pad=0.02); cb.set_label('total current density |J| (A/cm^2); values below 1e-8 shown lightest')
fig.savefig(os.path.join(HERE, 'fig6_current_map.png'), bbox_inches='tight'); plt.close(fig)
print('done')
