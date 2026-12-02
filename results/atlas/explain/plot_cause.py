"""Why TANS stores less at 77 K but SONOS stores more (V5 run 2, ATLAS-only).
fig_cause_1_band.png: band diagrams at the end of the +16 V Program pulse (pulse .str, x = 1.5 um).
fig_cause_2_why.png : (a) nitride CB edge at the tunnel interface vs the Si electron Fermi level over time (end points from .str,
                      times between from Q(t) with the end charge shape), (b) Fermi-Dirac occupation, (c) stored charge per decade.
Run: python3 -I plot_cause.py <folder holding the run-2 upload folders> (from this folder)."""
import os, sys, glob, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

UP = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(HERE, '..', 'V5_run2')
SRC = {('SONOS', 300): 'v5b_0748cf2d-300_1/300_1', ('SONOS', 77): 'v5b_fb23cf9a-77_1/77_1',
       ('TANS', 300): 'v5b_c9bac184-300/300', ('TANS', 77): 'v5c_77/77'}
TC = {300: '#257de0', 77: '#f47230'}
INK, INK2, GRID, GRAY = '#191919', '#666666', '#e6e6e6', '#efefef'
plt.rcParams.update({'font.family': ['DejaVu Sans', 'WenQuanYi Zen Hei'], 'font.size': 8, 'axes.edgecolor': INK2,
                     'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.titlesize': 9,
                     'axes.titleweight': 'bold', 'legend.frameon': False, 'lines.linewidth': 1.7})
Q_E, EPS0, EOX = 1.602e-19, 8.854e-14, 3.9


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)


def load_str(p):
    C, N, codes = {}, {}, None
    for l in open(p, errors='ignore'):
        t = l[:2]
        if t == 'c ':
            a = l.split(); C[int(a[1])] = (float(a[2]), float(a[3]))
        elif t == 's ':
            codes = [int(x) for x in l.split()[2:]]
        elif t == 'n ':
            a = l.split(); v = np.array([float(x) for x in a[3:]]); N[(int(a[1]) + 1, int(round(v[0])))] = v
    return C, N, {c: i for i, c in enumerate(codes)}


def cut(S, code, x0=1.5):
    """values along x = x0; column 0 = distance from the Si/tunnel-oxide interface toward the gate (nm), 1 = region."""
    C, N, ix = S
    out = [(-C[c][1] * 1e3, r, v[ix[code]]) for (c, r), v in N.items() if abs(C[c][0] - x0) < 1e-6 and r in (3, 4, 5, 6, 7)]
    order = {6: 0, 5: 1, 4: 2, 3: 3, 7: 4}
    out.sort(key=lambda r: (r[0], order[r[1]]))
    return np.array(out)


def rd(p):
    return np.array([[float(x) for x in l.split()[1:]] for l in open(p) if l.startswith('d ')])


D = {}
for (dev, T), b in SRC.items():
    S = load_str(glob.glob(os.path.join(UP, b, f'{dev}_PGM_pulse_nt_*.str'))[0])
    tox = 1.0 if dev == 'TANS' else 3.0
    eb = 3.9 if dev == 'SONOS' else 9.3
    ec, ps, E, nt, pt = (cut(S, c) for c in (114, 100, 103, 169, 168))
    at = lambda a, z, r: a[(np.abs(a[:, 0] - z) < 1e-4) & (a[:, 1] == r), 2][0]
    m = nt[:, 1] == 4
    z, n = nt[m, 0], nt[m, 2] - pt[m, 2]
    sig = n * np.gradient(z) * 1e-7
    eot = tox + 7 * EOX / 7.5 + 8 * EOX / eb
    dF = Q_E * np.sum(sig * ((tox + 7 - z) * EOX / 7.5 + 8 * EOX / eb) * 1e-7) / (EOX * EPS0) / (eot * 1e-7)
    D[dev, T] = dict(ec=ec, tox=tox, Ecs=at(ec, 0, 6), Ecn=at(ec, tox, 4), Vox=at(ps, tox, 5) - at(ps, 0, 5),
                     Fend=np.median(E[E[:, 1] == 5, 2]), F0=np.median(E[E[:, 1] == 5, 2]) + dF,
                     log=rd(os.path.join(LOGS, f'{dev}_TRNS_PGM_temp_{T}.log')))
    d = D[dev, T]; d['delta'] = d['Ecn'] - d['Ecs'] + d['Vox']
    print(dev, T, {k: round(float(d[k]), 4) for k in ('Ecs', 'Ecn', 'Vox', 'delta')}, f"F0 {d['F0']:.3e} Fend {d['Fend']:.3e}")

# ---------------- fig 1: bands ----------------
fig, axs = plt.subplots(2, 2, figsize=(10, 7.4), dpi=200, gridspec_kw={'height_ratios': [1, 1.15]})
for col, dev in enumerate(('SONOS', 'TANS')):
    tox = D[dev, 300]['tox']
    for row in range(2):
        ax = axs[row, col]
        lim = (-4, tox + 7 + 3) if row == 0 else (-2.0, tox + (2.2 if dev == 'SONOS' else 1.6))
        for a, c, name in ((lim[0], 0, 'Si'), (0, tox, '터널 산화막' if row == 0 else '산화막'), (tox, tox + 7, 'nitride'), (tox + 7, lim[1] + 1, 'blocking')):
            if name != 'Si':
                ax.axvspan(a, c, color=GRAY if name != 'nitride' else '#f7f7f7', zorder=0, lw=0)
            if a < lim[1]:
                ax.text((max(a, lim[0]) + min(c, lim[1])) / 2, 1.0, name,
                        transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=7, color=INK2)
        for T in (300, 77):
            ec = D[dev, T]['ec']
            ax.plot(ec[:, 0], ec[:, 2], color=TC[T], label=f'Ec {T} K')
            if row == 1:
                if T == 77:
                    si = ec[ec[:, 1] == 6]
                    ax.fill_between(si[:, 0], si[:, 2], 0, where=si[:, 2] < 0, color=INK2, alpha=0.18, lw=0)
        ax.axhline(0, color=INK, lw=1.0, ls='--')
        ax.text(lim[0] + 0.1, 0.04, 'Si 전자 페르미 준위 (0 eV)', fontsize=7, color=INK, va='bottom')
        ax.set_xlim(*lim)
        ax.set_ylim(*((-6.5, 4.0) if row == 0 else (-1.6, 1.0)))
        ax.set_xlabel('Si 표면에서 게이트 쪽 거리 (nm)'); ax.set_ylabel('에너지 (eV)')
        style(ax)
    axs[0, col].set_title(f'({"ab"[col]}) {dev}: 프로그램 펄스 끝 (+16 V) 전도대 Ec', pad=14)
    axs[1, col].set_title(f'({"cd"[col]}) {dev}: 터널 산화막 부근 확대', pad=14)
    axs[0, col].legend(fontsize=7, loc='lower left')
ax = axs[1, 0]
ax.annotate('nitride 전도대 -0.93 eV\n= Si 전자보다 아래\n→ 전자가 그대로 터널링', xy=(3.0, -0.93), xytext=(3.12, 0.25), fontsize=7.5, color=INK,
            arrowprops=dict(arrowstyle='->', color=INK2, lw=0.8))
ax.text(-1.95, -0.55, '색칠 = Si 전자가\n차 있는 에너지', fontsize=7, color=INK2)
ax = axs[1, 1]
for T, xt in ((300, (1.3, 0.78)), (77, (1.3, 0.5))):
    v = D['TANS', T]['Ecn']
    ax.annotate(f'{T} K: +{v:.3f} eV (전자보다 위)', xy=(1.0, v), xytext=xt, fontsize=7.5, color=TC[T],
                arrowprops=dict(arrowstyle='->', color=TC[T], lw=0.8))
ax.text(-1.95, 0.45, 'nitride 전도대가 Si 전자보다 위\n→ 그 높이를 넘을 열에너지가\n   있는 전자만 들어감', fontsize=7.5, color=INK)
ax.text(-1.95, -0.55, '색칠 = Si 전자가\n차 있는 에너지', fontsize=7, color=INK2)
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'fig_cause_1_band.png'))

# ---------------- fig 2: why ----------------
fig, axs = plt.subplots(1, 3, figsize=(12.5, 4.0), dpi=200, gridspec_kw={'width_ratios': [1.35, 1, 0.85]})
ax = axs[0]
for dev, ls in (('SONOS', '-'), ('TANS', '--')):
    for T in (300, 77):
        d = D[dev, T]; L = d['log']
        m = (L[:, 0] >= 1e-10) & (L[:, 0] <= 1e-4) & (L[:, 1] > 15.9)
        t, Q = L[m, 0], -L[m, 19]
        F = d['F0'] - (d['F0'] - d['Fend']) * Q / Q[-1]
        y = d['delta'] - F * d['tox'] * 1e-7 + d['Ecs']   # nitride Ec at the tunnel interface - Si Fermi level
        ax.semilogx(t, y, ls, color=TC[T], label=f'{dev} {T} K')
        ax.plot(t[-1], d['Ecn'], 'o', color=TC[T], ms=4)
ax.axhline(0, color=INK, lw=1.0)
ax.axhspan(0, 0.6, color='#fdeee6', zorder=0, lw=0)
for dev, mk in (('SONOS', 's'), ('TANS', 'D')):
    d = D[dev, 300]; y0 = d['delta'] - d['F0'] * d['tox'] * 1e-7 + d['Ecs']
    ax.plot(3e-10, y0, mk, mfc='white', mec=INK, ms=5)
    ax.text(3.6e-10, y0, f' {dev} 시작\n (전하 0, +16 V) {y0:+.2f}', fontsize=6.5, color=INK, va='center')
ax.text(2.2e-10, 0.47, 'Si 페르미 준위(0 eV)보다 위: 열에너지가 있는 전자만 들어감', fontsize=7.5, color=INK)
ax.text(2.2e-10, -0.33, 'Si 페르미 준위(0 eV)보다 아래: 전자가 그대로 들어감', fontsize=7.5, color=INK)
ax.set_ylim(-2.25, 0.6); ax.set_xlim(2e-10, 1e-4)
ax.set_xlabel('time (s)'); ax.set_ylabel('터널 산화막 쪽 nitride 전도대 에너지 (eV)')
ax.set_title('(a) 전자가 들어갈 자리의 높이 (터널 산화막 쪽)')
ax.legend(fontsize=7, loc='lower right', ncol=2); style(ax)
ax.text(1.5e-8, -0.78, '채운 점 = 펄스 끝 .str 값 (정확)\n선 = 저장 전하 Q(t)로 계산한 근사\n     (전하 분포 모양은 펄스 끝과 같다고 가정)', fontsize=6.5, color=INK2)

ax = axs[1]
e = np.linspace(-0.05, 0.4, 400)
for T in (300, 77):
    kT = 8.617e-5 * T
    ax.semilogy(e, 1 / (1 + np.exp(e / kT)), color=TC[T], label=f'{T} K (kT {kT * 1e3:.1f} meV)')
for T, v in ((300, D['TANS', 300]['Ecn']), (77, D['TANS', 77]['Ecn'])):
    ax.axvline(v, color=TC[T], lw=0.9, ls=':')
f3, f7 = 1 / (1 + np.exp(0.077 / (8.617e-5 * 300))), 1 / (1 + np.exp(0.077 / (8.617e-5 * 77)))
ax.plot([0.077, 0.077], [f7, f3], 'k-', lw=0.8)
ax.text(0.085, 3e-4, f'0.077 eV에서\n300 K {f3:.2f}\n77 K {f7:.0e}\n→ 약 {round(f3 / f7, -3):.0f}배', fontsize=7, color=INK)
ax.text(0.20, 2e-2, 'TANS 펄스 끝 높이\n(77 K 0.077, 300 K 0.344)', fontsize=6.5, color=INK2)
ax.set_ylim(1e-12, 2); ax.set_xlim(-0.05, 0.4)
ax.set_xlabel('에너지 (eV)   [Si 페르미 준위 = 0 eV]'); ax.set_ylabel('그 에너지에 전자가 있을 확률')
ax.set_title('(b) 높은 에너지 전자의 비율')
ax.legend(fontsize=7, loc='lower left'); style(ax)

ax = axs[2]
vals = []
for dev in ('SONOS', 'TANS'):
    for T in (300, 77):
        L = D[dev, T]['log']; m = (L[:, 0] >= 1e-8) & (L[:, 0] <= 1e-4) & (L[:, 1] > 15.9)
        vals.append((dev, T, np.polyfit(np.log10(L[m, 0]), -L[m, 19], 1)[0]))
xs = [0, 0.8, 2.2, 3.0]
for x, (dev, T, s) in zip(xs, vals):
    ax.bar(x, s * 1e15, width=0.7, color=TC[T])
    ax.text(x, s * 1e15 + 0.08, f'{s * 1e15:.2f}', ha='center', fontsize=7, color=INK)
ax.set_xticks(xs); ax.set_xticklabels([f'{d}\n{T} K' for d, T, _ in vals])
ax.text(0.4, 4.35, f'비율 {vals[0][2] / vals[1][2]:.2f}', ha='center', fontsize=7.5, color=INK)
ax.text(2.6, 4.35, f'비율 {vals[2][2] / vals[3][2]:.2f}\n(온도비 3.90)', ha='center', fontsize=7.5, color=INK)
ax.set_ylim(0, 5.0)
ax.set_ylabel('시간 10배당 늘어난 전하 (1e-15 C/um)')
ax.set_title('(c) 10 ns–100 us 저장 속도')
style(ax); ax.grid(False, axis='x')
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'fig_cause_2_why.png'))
