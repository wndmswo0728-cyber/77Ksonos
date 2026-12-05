"""Convert the V5 run-2 memory-window outputs (SONOS/TANOS/TANS, 300/77 K) into tab-separated .txt files for Origin.

python3 -I make_origin_txt.py <folder with SONOS_300, SONOS_77, TANOS_300, ... (unzipped uploads)> <strlib dir> <output dir>
  uploads: SONOS 300 300_1.zip, SONOS 77 77_1.zip, TANOS 300 300_1.zip, TANOS 77 77_1.zip, TANS 300 300.zip, TANS 77 77.zip (2026-12-02)
  strlib dir: results/atlas/RET_SONOS_FLOORTEST
Every file: first line = column names with units, tab-separated, empty cells where a column is shorter or a value is not
defined (Origin: Import ASCII). Energies: 0 eV = substrate Fermi level; gate Fermi level = -Vg (eV).
"""
import glob
import os
import sys
import numpy as np

SRC, LIB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, LIB)
from strlib import load  # noqa: E402

DEVS, TS = ('SONOS', 'TANOS', 'TANS'), (300, 77)
X_GATE = 1.5          # um, gate centre (cut line)
Y_SI_MAX = 0.1        # um, cut line ends 100 nm into the silicon
REG = {3: 'blocking', 4: 'nitride', 5: 'tunnel', 6: 'Si'}
CLIM = 4.5e13        # cm-3, ATLAS METHOD CLIM.DD default
os.makedirs(OUT, exist_ok=True)


def one(pattern):
    f = glob.glob(pattern)
    assert len(f) == 1, (pattern, f)
    return f[0]


def log(p):
    cols, rows = None, []
    for l in open(p, errors='ignore'):
        if l.startswith('p '):
            cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '):
            rows.append([float(x) for x in l.split()[1:]])
    L = np.array(rows)
    return {c: L[:, i] for i, c in enumerate(cols)}


def write(name, cols):
    """name: '<folder>/<file>'; cols: list of (header, 1-D array); shorter columns padded with empty cells."""
    n = max(len(a) for _, a in cols)
    os.makedirs(os.path.dirname(os.path.join(OUT, name)), exist_ok=True)
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        f.write('\t'.join(h for h, _ in cols) + '\r\n')
        for i in range(n):
            f.write('\t'.join(f'{a[i]:.6e}' if i < len(a) and np.isfinite(a[i]) else '' for _, a in cols) + '\r\n')
    print('wrote', name, n, 'rows', len(cols), 'cols')


def cut(dev, T, kind):
    """nodes on the gate-centre line from the blocking oxide to 100 nm into Si, ordered top -> bottom (double points kept)."""
    codes, A = load(one(f'{SRC}/{dev}_{T}/{dev}_{kind}_nt_*.str'))
    ix = {c: 3 + i for i, c in enumerate(codes)}
    B = A[(np.abs(A[:, 0] - X_GATE) < 1e-9) & np.isin(A[:, ix[513]], list(REG)) & (A[:, 1] <= Y_SI_MAX + 1e-9)]
    B = B[np.lexsort((B[:, ix[513]], B[:, 1]))]
    # the Si/SiO2 interface is a single node: drop its copy listed under the tunnel oxide (it carries the Si values)
    keep = ~((B[:, ix[513]] == 5) & np.isin(np.round(B[:, 1], 9), np.round(B[B[:, ix[513]] == 6, 1], 9)))
    B = B[keep]
    return {'y': B[:, 1] * 1e3, 'reg': B[:, ix[513]], **{c: B[:, ix[c]] for c in (114, 113, 111, 112, 103, 121, 169, 106, 107)}}


# 01 Id-Vg (2nd go atlas static reads, VD 0.1 V): gate bias = code 2, drain current = code 22
STATE = {'initial': 'initial', 'PGM': 'after_PGM', 'ERS': 'after_ERS'}
for dev in DEVS:
    for T in TS:
        cols = []
        for st in ('initial', 'PGM', 'ERS'):
            L = log(one(f'{SRC}/{dev}_{T}/{dev}_{st}_nt_*.log'))
            assert np.allclose(L[4], 0.1), (dev, T, st)          # drain bias 0.1 V on every logged point
            cols += [(f'Vg_{STATE[st]} (V)', L[2]), (f'Id_{STATE[st]} (A)', np.abs(L[22]))]
        write(f'01_IdVg/IdVg_{dev}_{T}K.txt', cols)

# 02/03 Program and Erase vs time: time, gate bias, nitride charge, |currents| (SONOS.CURR, A, width 1 um)
for dev in DEVS:
    for pulse, folder, name in (('PGM', '02_Program_vs_time', 'Program'), ('ERS', '03_Erase_vs_time', 'Erase')):
        cols = []
        for T in TS:
            L = log(one(f'{SRC}/{dev}_{T}/TRNS_{pulse}_nt_*.log'))
            t = L[61]
            if pulse == 'ERS':                                   # Erase continues the Program run: start its time at 0
                t0 = log(one(f'{SRC}/{dev}_{T}/TRNS_PGM_nt_*.log'))[61][-1]
                assert abs(t[0] - t0) < 1e-6 * t0
                t = t - t0
            # currents with the ATLAS sign (as TonyPlot shows them): the sign flips inside some files (TANS: back-tunnelling
            # after the Program pulse), so absolute values would hide the direction
            cols += [(f'time_{T}K (s)', t), (f'Vg_{T}K (V)', L[2]), (f'charge_{T}K (C)', L[3000]),
                     (f'I_tunnel_electron_{T}K (A)', L[2279]), (f'I_tunnel_hole_{T}K (A)', L[2281]),
                     (f'I_blocking_electron_{T}K (A)', L[2280])]
        write(f'{folder}/{name}_{dev}.txt', cols)

# 04 trapped electrons in the nitride nt(y): 0 V state used by the reads, then the pulse end (gate at +16 / -12 V)
for dev in DEVS:
    cols, y_ref = [], None
    for kind, lab in (('PGM', 'after_PGM'), ('ERS', 'after_ERS'), ('PGM_pulse', 'PGM_pulse_end'), ('ERS_pulse', 'ERS_pulse_end')):
        for T in TS:
            c = cut(dev, T, kind)
            m = c['reg'] == 4
            if y_ref is None:
                y_ref = c['y'][m]
                cols.append(('y (nm)', y_ref))
            assert np.allclose(c['y'][m], y_ref)
            cols.append((f'nt_{lab}_{T}K (cm-3)', c[169][m]))
    write(f'04_Trapped_electrons/TrappedElectrons_{dev}.txt', cols)

# 05/06 band diagram and electric field at the pulse end (team decks saved PGM/ERS here), 300 and 77 K in one file
for dev in DEVS:
    for kind, lab in (('PGM_pulse', 'during_Program'), ('ERS_pulse', 'during_Erase')):
        bands, field, y_ref = [], [], None
        for T in TS:
            c = cut(dev, T, kind)
            if y_ref is None:
                y_ref = c['y']
                bands.append(('y (nm)', y_ref)); field.append(('y (nm)', y_ref))
            assert np.allclose(c['y'], y_ref)
            # quasi-Fermi levels only in Si and only where that carrier density >= CLIM.DD (4.5e13 cm-3, ATLAS default; below it
            # ATLAS does not enforce convergence): stack values are arbitrary (e.g. Efp +20 eV in the nitride) and the 77 K Erase
            # minority-electron Efn in accumulated Si is 0.6-1.1 eV with n 1e-16..1e-2 cm-3 (numerical; physically Efn = Efp = 0)
            si = c['reg'] == 6
            efn = np.where(si & (c[106] >= CLIM), c[111], np.nan)
            efp = np.where(si & (c[107] >= CLIM), c[112], np.nan)
            bands += [(f'Ec_{T}K (eV)', c[114]), (f'Ev_{T}K (eV)', c[113]), (f'Efn_{T}K (eV)', efn), (f'Efp_{T}K (eV)', efp)]
            field += [(f'E_magnitude_{T}K (MV/cm)', c[103] / 1e6), (f'Ey_{T}K (MV/cm)', c[121] / 1e6)]
        write(f'05_Band_diagram/Band_{dev}_{lab}.txt', bands)
        write(f'06_Electric_field/Field_{dev}_{lab}.txt', field)

# 07 VT / MW table (VT at |Id| = 1e-9 A, log interpolation; same rule as run2.py)
def vt(vg, i, c=1e-9):
    k = np.where((i[:-1] < c) & (i[1:] >= c))[0]
    if not len(k):
        return np.nan
    k = k[0]
    return vg[k] + (np.log10(c) - np.log10(i[k])) / (np.log10(i[k + 1]) - np.log10(i[k])) * (vg[k + 1] - vg[k])


rows = []
for dev in DEVS:
    for T in TS:
        v = {}
        for st in ('initial', 'PGM', 'ERS'):
            L = log(one(f'{SRC}/{dev}_{T}/{dev}_{st}_nt_*.log'))
            v[st] = vt(L[2], np.abs(L[22]))
        rows.append((dev, T, v['initial'], v['PGM'], v['ERS'], v['PGM'] - v['ERS']))
os.makedirs(os.path.join(OUT, '07_VT_MW_table'), exist_ok=True)
with open(os.path.join(OUT, '07_VT_MW_table', 'VT_MW_table.txt'), 'w', newline='') as f:
    f.write('device\tT(K)\tVT_initial(V)\tVT_PGM(V)\tVT_ERS(V)\tMW(V)\r\n')
    for r in rows:
        f.write(f'{r[0]}\t{r[1]}\t{r[2]:.4f}\t{r[3]:.4f}\t{r[4]:.4f}\t{r[5]:.4f}\r\n')
print('wrote 07_VT_MW_table/VT_MW_table.txt')
for r in rows:
    print('  ', r[0], r[1], ' '.join(f'{x:.4f}' for x in r[2:]))
