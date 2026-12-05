"""Exact check of the Origin txt files against the ATLAS logs/.str (raw export).
python3 -I verify_origin_txt.py <unzipped MW_origin_txt folder> <unzipped uploads folder> <strlib dir>"""
import sys, glob, numpy as np
Z, SRC = sys.argv[1], sys.argv[2]; sys.path.insert(0, sys.argv[3]); from strlib import load
bad, n_cols = [], 0
def txt(p):
    raw = open(p, 'rb').read().decode(); lines = [l for l in raw.split('\r\n') if l]
    h = lines[0].split('\t'); A = [[float(x) if x else np.nan for x in l.split('\t')] for l in lines[1:]]
    return h, np.array(A)
def log(p):
    cols, rows = None, []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    L = np.array(rows); return {c: L[:, i] for i, c in enumerate(cols)}
def eq(name, a, b):
    global n_cols; n_cols += 1
    a = a[~np.isnan(a)]
    if len(a) != len(b) or not np.allclose(a, b, rtol=1e-8, atol=1e-300): bad.append(name)
src = lambda d, T, pat: glob.glob(f'{SRC}/{d}_{T}/{pat}')[0]
for d in ('SONOS', 'TANOS', 'TANS'):
    for T in (300, 77):
        h, A = txt(f'{Z}/01_IdVg/IdVg_{d}_{T}K.txt')
        for st, lab in (('initial', 'initial'), ('PGM', 'after_PGM'), ('ERS', 'after_ERS')):
            L = log(src(d, T, f'{d}_{st}_nt_*.log'))
            eq(f'IdVg {d}{T}{st} Vg', A[:, h.index(f'Vg_{lab} (V)')], L[2]); eq(f'IdVg {d}{T}{st} Id', A[:, h.index(f'Id_{lab} (A)')], L[22])
    for pulse, f in (('PGM', f'02_Program_vs_time/Program_{d}.txt'), ('ERS', f'03_Erase_vs_time/Erase_{d}.txt')):
        h, A = txt(f'{Z}/{f}')
        for T in (300, 77):
            L = log(src(d, T, f'TRNS_{pulse}_nt_*.log'))
            for nm, k in (('time', 61), ('Vg', 2), ('charge', 3000), ('I_tunnel_electron', 2279), ('I_tunnel_hole', 2281), ('I_blocking_electron', 2280)):
                j = [i for i, x in enumerate(h) if x.startswith(f'{nm}_{T}K')][0]; eq(f'{pulse} {d}{T} {nm}', A[:, j], L[k])
    def stcut(T, kind):
        codes, S = load(src(d, T, f'{d}_{kind}_nt_*.str')); ix = {c: 3 + i for i, c in enumerate(codes)}
        B = S[(np.abs(S[:, 0] - 1.5) < 1e-9) & np.isin(S[:, ix[513]], (3, 4, 5, 6))]; B = B[np.lexsort((B[:, ix[513]], B[:, 1]))]
        allx = S[np.abs(S[:, 0] - 1.5) < 1e-9]
        other = allx[~np.isin(allx[:, ix[513]], (3, 4, 5, 6))]       # nodes left out (gate electrode, air): must carry no data
        if np.any(other[:, [ix[c] for c in (114, 113, 103, 169)]] != 0): bad.append(f'nonzero data in left-out region {d}{T}{kind}')
        return B, ix
    h, A = txt(f'{Z}/04_Trapped_electrons/TrappedElectrons_{d}.txt')
    for kind, lab in (('PGM', 'after_PGM'), ('ERS', 'after_ERS'), ('PGM_pulse', 'PGM_pulse_end'), ('ERS_pulse', 'ERS_pulse_end')):
        for T in (300, 77):
            B, ix = stcut(T, kind); eq(f'nt y {d}', A[:, 0], B[:, 1]); eq(f'nt {d}{T}{kind}', A[:, h.index(f'nt_{lab}_{T}K (cm-3)')], B[:, ix[169]])
    for kind, lab in (('PGM_pulse', 'during_Program'), ('ERS_pulse', 'during_Erase')):
        hb, Bd = txt(f'{Z}/05_Band_diagram/Band_{d}_{lab}.txt'); hf, F = txt(f'{Z}/06_Electric_field/Field_{d}_{lab}.txt')
        for T in (300, 77):
            B, ix = stcut(T, kind)
            eq(f'band y {d}', Bd[:, 0], B[:, 1]); eq(f'field y {d}', F[:, 0], B[:, 1])
            for nm, k in (('Ec', 114), ('Ev', 113), ('Electron_QFL', 111), ('Hole_QFL', 112)):
                eq(f'band {d}{T}{lab} {nm}', Bd[:, hb.index(f'{nm}_{T}K (eV)')], B[:, ix[k]])
            for nm, k in (('E_field_magnitude', 103), ('E_field_y', 121)):
                eq(f'field {d}{T}{lab} {nm}', F[:, hf.index(f'{nm}_{T}K (V/cm)')], B[:, ix[k]])
print(f'{n_cols} columns compared value by value with the ATLAS files; mismatches: {bad if bad else "none"}')
