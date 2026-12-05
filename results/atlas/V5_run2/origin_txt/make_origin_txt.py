"""V5 run-2 memory-window outputs (SONOS/TANOS/TANS, 300/77 K) -> tab-separated .txt for Origin, values exactly as ATLAS wrote them.

User (2026-12-05): no processing; export what TonyPlot shows. So: ATLAS units (V, A, C, s, um, eV, V/cm, cm-3), signed values, original
times, both quasi-Fermi levels, every node on the cut line (interface nodes listed once per region, as in the .str).
The only choices made here: the cut line (x = 1.5 um, gate centre, vertical) and which quantities are written.

python3 -I make_origin_txt.py <folder with SONOS_300, SONOS_77, TANOS_300, ... (unzipped uploads)> <strlib dir> <output dir>
  uploads: SONOS 300 300_1.zip, SONOS 77 77_1.zip, TANOS 300 300_1.zip, TANOS 77 77_1.zip, TANS 300 300.zip, TANS 77 77.zip (2026-12-02)
  strlib dir: results/atlas/RET_SONOS_FLOORTEST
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
SOLVED = (3, 4, 5, 6)  # regions with a solution on the cut line: blocking insulator, nitride, tunnel oxide, silicon
                       # (region 7 = gate electrode and region 1 = air carry no band/field values in the .str: all 0)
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
            f.write('\t'.join(f'{a[i]:.9e}' if i < len(a) else '' for _, a in cols) + '\r\n')
    print('wrote', name, n, 'rows', len(cols), 'cols')


def cut(dev, T, kind):
    """every .str node on x = 1.5 um in the solved regions, top -> bottom; a node shared by two regions appears once per region."""
    codes, A = load(one(f'{SRC}/{dev}_{T}/{dev}_{kind}_nt_*.str'))
    ix = {c: 3 + i for i, c in enumerate(codes)}
    B = A[(np.abs(A[:, 0] - X_GATE) < 1e-9) & np.isin(A[:, ix[513]], SOLVED)]
    B = B[np.lexsort((B[:, ix[513]], B[:, 1]))]
    return {'y': B[:, 1], 'reg': B[:, ix[513]], **{c: B[:, ix[c]] for c in (114, 113, 111, 112, 103, 121, 169)}}


# 01 Id-Vg: 2nd go atlas static reads (VD 0.1 V); gate voltage = log code 2, drain current = log code 22, as logged
STATE = {'initial': 'initial', 'PGM': 'after_PGM', 'ERS': 'after_ERS'}
for dev in DEVS:
    for T in TS:
        cols = []
        for st in ('initial', 'PGM', 'ERS'):
            L = log(one(f'{SRC}/{dev}_{T}/{dev}_{st}_nt_*.log'))
            cols += [(f'Vg_{STATE[st]} (V)', L[2]), (f'Id_{STATE[st]} (A)', L[22])]
        write(f'01_IdVg/IdVg_{dev}_{T}K.txt', cols)

# 02/03 Program and Erase transient logs: time (as logged; Erase continues the Program run), gate voltage, net charge
# (code 3000), SONOS.CURR currents (2279 tunnel electron, 2281 tunnel hole, 2280 blocking electron), signed as logged
for dev in DEVS:
    for pulse, folder, name in (('PGM', '02_Program_vs_time', 'Program'), ('ERS', '03_Erase_vs_time', 'Erase')):
        cols = []
        for T in TS:
            L = log(one(f'{SRC}/{dev}_{T}/TRNS_{pulse}_nt_*.log'))
            cols += [(f'time_{T}K (s)', L[61]), (f'Vg_{T}K (V)', L[2]), (f'charge_{T}K (C)', L[3000]),
                     (f'I_tunnel_electron_{T}K (A)', L[2279]), (f'I_tunnel_hole_{T}K (A)', L[2281]),
                     (f'I_blocking_electron_{T}K (A)', L[2280])]
        write(f'{folder}/{name}_{dev}.txt', cols)

# 04 trapped electron density (code 169) on the cut line: 0 V state used by the reads and the pulse end (gate at +16 / -12 V)
for dev in DEVS:
    cols, y_ref = [], None
    for kind, lab in (('PGM', 'after_PGM'), ('ERS', 'after_ERS'), ('PGM_pulse', 'PGM_pulse_end'), ('ERS_pulse', 'ERS_pulse_end')):
        for T in TS:
            c = cut(dev, T, kind)
            if y_ref is None:
                y_ref = c['y']
                cols.append(('y (um)', y_ref))
            assert np.array_equal(c['y'], y_ref)
            cols.append((f'nt_{lab}_{T}K (cm-3)', c[169]))
    write(f'04_Trapped_electrons/TrappedElectrons_{dev}.txt', cols)

# 05/06 band diagram (con.band 114, val.band 113, electron QFL 111, hole QFL 112) and field (|E| 103, Ey 121) at the pulse end
for dev in DEVS:
    for kind, lab in (('PGM_pulse', 'during_Program'), ('ERS_pulse', 'during_Erase')):
        bands, field, y_ref = [], [], None
        for T in TS:
            c = cut(dev, T, kind)
            if y_ref is None:
                y_ref = c['y']
                bands.append(('y (um)', y_ref)); field.append(('y (um)', y_ref))
            assert np.array_equal(c['y'], y_ref)
            bands += [(f'Ec_{T}K (eV)', c[114]), (f'Ev_{T}K (eV)', c[113]),
                      (f'Electron_QFL_{T}K (eV)', c[111]), (f'Hole_QFL_{T}K (eV)', c[112])]
            field += [(f'E_field_magnitude_{T}K (V/cm)', c[103]), (f'E_field_y_{T}K (V/cm)', c[121])]
        write(f'05_Band_diagram/Band_{dev}_{lab}.txt', bands)
        write(f'06_Electric_field/Field_{dev}_{lab}.txt', field)


# 07 VT / MW table (derived: VT at |Id| = 1e-9 A by log interpolation, same rule as run2.py)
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
