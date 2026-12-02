"""One-figure explanation: why TANS stores less at 77 K and SONOS does not (V5 run 2, ATLAS-only).
(a) energy levels at the end of the +16 V Program pulse (pulse .str, x = 1.5 um): Si electrons (Si Ec .. Si Fermi level) and the
    nitride conduction-band edge at the tunnel oxide; (b) Si electrons per energy (Fermi-Dirac, same energy axis);
(c) TANS stored charge vs time. Energies are the ATLAS .str values (eV); the Si electron Fermi level is 0.00 eV in these files.
Run: python3 -I plot_simple.py <folder holding the run-2 upload folders> (from this folder)."""
import os, sys, glob, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

UP = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(HERE, '..', 'V5_run2')
SRC = {('SONOS', 300): 'v5b_0748cf2d-300_1/300_1', ('SONOS', 77): 'v5b_fb23cf9a-77_1/77_1',
       ('TANS', 300): 'v5b_c9bac184-300/300', ('TANS', 77): 'v5c_77/77'}
TC = {300: '#257de0', 77: '#f47230'}
INK, INK2, GRID, ELEC = '#191919', '#666666', '#e6e6e6', '#cfcfcf'
plt.rcParams.update({'font.family': ['DejaVu Sans', 'WenQuanYi Zen Hei'], 'font.size': 8, 'axes.edgecolor': INK2,
                     'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.titlesize': 9,
                     'axes.titleweight': 'bold', 'legend.frameon': False, 'lines.linewidth': 1.7})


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


def node(S, code, y_um, reg, x0=1.5):
    C, N, ix = S
    return [v[ix[code]] for (c, r), v in N.items() if r == reg and abs(C[c][0] - x0) < 1e-6 and abs(C[c][1] - y_um) < 1e-7][0]


E = {}
for (dev, T), b in SRC.items():
    S = load_str(glob.glob(os.path.join(UP, b, f'{dev}_PGM_pulse_nt_*.str'))[0])
    tox = 1.0 if dev == 'TANS' else 3.0
    E[dev, T] = dict(Ecs=node(S, 114, 0.0, 6), Ecn=node(S, 114, -tox * 1e-3, 4))
    print(dev, T, {k: round(float(v), 4) for k, v in E[dev, T].items()})

fig, axs = plt.subplots(1, 3, figsize=(13, 4.6), dpi=200, gridspec_kw={'width_ratios': [1.25, 0.8, 1.25]})
YL = (-1.1, 0.55)
YA = (-1.1, 0.55)

# (a) energy levels
ax = axs[0]
xs = {('SONOS', 300): 0, ('SONOS', 77): 1, ('TANS', 300): 2.5, ('TANS', 77): 3.5}
for k, x in xs.items():
    dev, T = k; e = E[k]
    ax.add_patch(plt.Rectangle((x - 0.32, e['Ecs']), 0.64, -e['Ecs'], color=ELEC, lw=0))
    ax.plot([x - 0.4, x + 0.4], [e['Ecn']] * 2, color=TC[T], lw=3)
    ax.text(x, e['Ecn'] + (0.04 if e['Ecn'] > 0 else -0.09), f"{e['Ecn']:+.2f} eV", ha='center', fontsize=7.5, color=TC[T])
    up = e['Ecn'] > 0
    ax.annotate('', xy=(x + 0.25, e['Ecn'] + (-0.01 if up else 0.02)), xytext=(x + 0.25, 0.0 if up else e['Ecs']),
                arrowprops=dict(arrowstyle='->', color=INK, lw=0.9))
ax.axhline(0, color=INK, lw=0.8, ls='--')
ax.text(1.75, 0.02, 'Si 페르미 준위 0 eV', ha='center', va='bottom', fontsize=7, color=INK)
ax.text(1.75, -0.62, 'SONOS:\nnitride 전도대가\n전자보다 아래\n→ 그냥 들어감', ha='center', fontsize=7.5, color=INK)
ax.text(1.75, 0.22, 'TANS:\n전자보다 위\n→ 열에너지가 있는\n전자만 들어감', ha='center', fontsize=7.5, color=INK)
ax.add_patch(plt.Rectangle((2.35, -0.90), 0.25, 0.06, color=ELEC, lw=0))
ax.text(2.65, -0.87, '= Si 전자 (Si Ec ~ 페르미 준위)', va='center', fontsize=7, color=INK2)
ax.plot([2.33, 2.62], [-0.77] * 2, color=INK2, lw=3)
ax.text(2.65, -0.77, '= nitride 전도대 (터널 산화막 쪽)', va='center', fontsize=7, color=INK2)
ax.set_xlim(-0.6, 4.1); ax.set_ylim(*YL)
ax.set_xticks(list(xs.values())); ax.set_xticklabels([f'{d}\n{T} K' for d, T in xs]); ax.tick_params(axis='x', length=0, labelsize=8)
ax.set_ylabel('에너지 (eV)'); ax.set_title('(a) 프로그램 펄스 끝: 전자와 들어갈 자리의 에너지')
ax.grid(True, color=GRID, lw=0.6, axis='y')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)

# (b) Si electrons per energy (TANS Si Ec)
ax = axs[1]
e = np.linspace(-0.3, 0.55, 2000)
for T in (300, 77):
    kT = 8.617e-5 * T; ec = E['TANS', T]['Ecs']
    g = np.sqrt(np.clip(e - ec, 0, None)); n = g / (1 + np.exp(np.clip(e / kT, -700, 700)))
    n = n / n.max()
    n[n <= 0] = np.nan
    ax.semilogx(n, e, color=TC[T], label=f'{T} K')
    ax.plot([1e-12, 3], [ec, ec], color=TC[T], lw=0.7, ls='-.')
    ax.axhline(E['TANS', T]['Ecn'], color=TC[T], lw=1.0, ls=':')
ax.axhline(0, color=INK, lw=0.8, ls='--')
ax.text(1.5e-11, E['TANS', 300]['Ecn'] + 0.015, 'TANS 300 K nitride 전도대', fontsize=6.5, color=TC[300])
ax.text(1.5e-11, E['TANS', 77]['Ecn'] + 0.015, 'TANS 77 K nitride 전도대', fontsize=6.5, color=TC[77])
ax.text(1.5e-11, -0.30, '점쇄선 = Si 표면 Ec (TANS)', fontsize=7, color=INK)
ax.text(1.5e-11, -0.60, '77 K: 0 eV 위로는\n전자가 거의 없음\n(0.08 eV에서 300 K의 1/5000)', fontsize=7, color=INK)
ax.set_xlim(1e-12, 3); ax.set_ylim(*YL)
ax.set_xlabel('그 에너지의 Si 전자 수 (최대값 = 1)'); ax.set_ylabel('에너지 (eV)')
ax.set_title('(b) Si 전자가 어떤 에너지에 있나')
ax.legend(fontsize=7, loc='lower right'); ax.grid(True, color=GRID, lw=0.6)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)

# (c) TANS stored charge
ax = axs[2]
for T in (300, 77):
    A = np.array([[float(x) for x in l.split()[1:]] for l in open(os.path.join(LOGS, f'TANS_TRNS_PGM_temp_{T}.log')) if l.startswith('d ')])
    m = (A[:, 0] >= 1e-10) & (A[:, 0] <= 1e-4)
    ax.semilogx(A[m, 0], -A[m, 19] * 1e14, color=TC[T], label=f'TANS {T} K')
    ax.text(1.2e-4, -A[m, 19][-1] * 1e14, f'{-A[m, 19][-1] * 1e14:.2f}', va='center', fontsize=7.5, color=TC[T])
ax.axvspan(1e-10, 3e-9, color='#eef4fc', lw=0, zorder=0)
ax.axvspan(3e-9, 1e-4, color='#fdeee6', lw=0, zorder=0)
ax.text(1.2e-10, 4.75, '① nitride 전도대가\n전자보다 아래\n→ 빠르게 채움\n(1 ns: 77 K가 17 % 더 많음)', fontsize=7, color=INK, va='top')
ax.text(5e-9, 4.75, '② 쌓인 전자가 nitride 전도대를 밀어 올림\n→ 전자보다 위 → 열에너지 필요\n→ 300 K만 계속 채움 (77 K는 거의 멈춤)', fontsize=7, color=INK, va='top')
ax.set_xlim(1e-10, 1e-4); ax.set_ylim(0, 4.9)
ax.set_xlabel('time (s)'); ax.set_ylabel('저장된 전자 전하 (1e-14 C/um)')
ax.set_title('(c) TANS 프로그램 중 저장 전하')
ax.legend(fontsize=7, loc='lower right'); ax.grid(True, color=GRID, lw=0.6)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)

fig.tight_layout()
fig.savefig(os.path.join(HERE, 'fig_simple_TANS_SONOS.png'))
