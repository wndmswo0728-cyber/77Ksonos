# Check of the Origin txt files against the source logs/.str: python3 -I verify_origin_txt.py <unzipped MW_origin_txt> <unzipped uploads>
import sys, glob, os, numpy as np
Z, SRC = sys.argv[1], sys.argv[2]          # unzipped MW_origin_txt folder, unzipped uploads
q, e0 = 1.602176634e-19, 8.8541878e-14
EPS = {'SONOS': (3.9, 7.5, 3.9), 'TANOS': (9.3, 7.5, 3.9), 'TANS': (9.3, 7.5, 3.9)}   # blocking, nitride, tunnel (deck materials)
TUN = {'SONOS': -3.0, 'TANOS': -3.0, 'TANS': -1.0}; BLK_TOP = {'SONOS': -18.0, 'TANOS': -18.0, 'TANS': -16.0}; NIT_TOP = {'SONOS': -10.0, 'TANOS': -10.0, 'TANS': -8.0}
PHI = {'SONOS': 4.05, 'TANOS': 4.5, 'TANS': 4.5}
bad = []
def chk(cond, msg):
    if not cond: bad.append(msg)
    return cond
def txt(p):
    raw = open(p, 'rb').read()
    chk(b'\r\n' in raw and b'nan' not in raw.lower(), f'format {p}')
    lines = raw.decode().split('\r\n'); h = lines[0].split('\t')
    rows = [l.split('\t') for l in lines[1:] if l]
    chk(all(len(r) == len(h) for r in rows), f'column count {p}')
    A = np.array([[float(x) if x != '' else np.nan for x in r] for r in rows])
    return h, A
def log(p):
    cols, rows = None, []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    L = np.array(rows); return {c: L[:, i] for i, c in enumerate(cols)}
src = lambda d, T, pat: glob.glob(f'{SRC}/{d}_{T}/{pat}')[0]
same = lambda a, b: np.allclose(a, b, rtol=2e-6, atol=0)
def col(h, A, name):
    j = h.index(name); v = A[:, j]; return v[~np.isnan(v)]
def vt(vg, i, c=1e-9):
    k = np.where((i[:-1] < c) & (i[1:] >= c))[0][0]
    return vg[k] + (np.log10(c) - np.log10(i[k])) / (np.log10(i[k + 1]) - np.log10(i[k])) * (vg[k + 1] - vg[k])

print('== 01 Id-Vg and 07 table')
EXP = {('SONOS',300):(0.2458,4.7360,2.2655),('SONOS',77):(0.6557,5.2395,3.0958),('TANOS',300):(0.4961,7.7673,0.5051),
       ('TANOS',77):(0.8516,7.9082,0.9751),('TANS',300):(0.4101,5.8595,0.4093),('TANS',77):(0.7432,4.7428,0.7445)}
h7, A7 = None, [l.split('\t') for l in open(f'{Z}/07_VT_MW_table/VT_MW_table.txt').read().split('\n')[1:] if l.strip()]
tab = {(r[0], int(r[1])): [float(x) for x in r[2:]] for r in A7}
for (d, T), e in EXP.items():
    h, A = txt(f'{Z}/01_IdVg/IdVg_{d}_{T}K.txt'); v = []
    for st, lab in (('initial','initial'),('PGM','after_PGM'),('ERS','after_ERS')):
        L = log(src(d, T, f'{d}_{st}_nt_*.log')); vg, i = col(h, A, f'Vg_{lab} (V)'), col(h, A, f'Id_{lab} (A)')
        chk(same(vg, L[2]) and same(i, np.abs(L[22])), f'IdVg data {d}{T} {st}'); chk(np.all(np.diff(vg) > 0), f'Vg order {d}{T} {st}')
        v.append(vt(vg, i))
    mw = v[1] - v[2]
    ok = chk(np.allclose(v, e, atol=6e-5) and np.allclose(tab[(d, T)], v + [mw], atol=1e-4), f'VT {d}{T}')
    print(f'  {d:5s} {T:3d} K  VT init/PGM/ERS {v[0]:.4f}/{v[1]:.4f}/{v[2]:.4f}  MW {mw:.4f}  points {len(col(h,A,"Vg_initial (V)"))}/{len(col(h,A,"Vg_after_PGM (V)"))}/{len(col(h,A,"Vg_after_ERS (V)"))}  {"OK" if ok else "FAIL"}')

print('== 02/03 Program, Erase vs time')
for d in ('SONOS', 'TANOS', 'TANS'):
    for pulse, f in (('PGM', f'02_Program_vs_time/Program_{d}.txt'), ('ERS', f'03_Erase_vs_time/Erase_{d}.txt')):
        h, A = txt(f'{Z}/{f}')
        for T in (300, 77):
            L = log(src(d, T, f'TRNS_{pulse}_nt_*.log')); t = col(h, A, f'time_{T}K (s)'); Q = col(h, A, f'charge_{T}K (C)')
            Ie = col(h, A, f'I_tunnel_electron_{T}K (A)'); vg = col(h, A, f'Vg_{T}K (V)')
            t0 = log(src(d, T, 'TRNS_PGM_nt_*.log'))[61][-1] if pulse == 'ERS' else 0.0
            chk(same(t, L[61] - t0) or np.allclose(t, L[61] - t0, rtol=1e-6, atol=1e-15), f'time {d}{T}{pulse}')
            Ib = col(h, A, f'I_blocking_electron_{T}K (A)')
            chk(same(Q, L[3000]) and same(vg, L[2]) and same(Ie, L[2279]) and same(col(h, A, f'I_tunnel_hole_{T}K (A)'), L[2281])
                and same(Ib, L[2280]), f'transient data {d}{T}{pulse}')
            Qread = log(src(d, T, f'{d}_{pulse}_nt_*.log'))[3000][0]
            chk(abs(Q[-1] - Qread) < 1e-4 * abs(Qread), f'end charge vs read {d}{T}{pulse}')
            dt = np.diff(t); bal = np.sum((Ie[1:] - Ib[1:]) * dt) / (-(Q[-1] - Q[0]))   # electrons in (+) minus out to the gate, end-of-step rule
            print(f'  {d:5s} {pulse} {T:3d} K  t {t[0]:.1e}..{t[-1]:.6e} s  Vg max/min {vg.max():+.1f}/{vg.min():+.1f}  Q {Q[0]:.3e} -> {Q[-1]:.4e} (read {Qread:.4e})  '
                  f'int(I_tun_e - I_blk_e)dt / -dQ {bal:.3f}')

print('== 04/05/06 nitride charge, bands, field (pulse end) + Gauss law')
for d in ('SONOS', 'TANOS', 'TANS'):
    hn, N = txt(f'{Z}/04_Trapped_electrons/TrappedElectrons_{d}.txt'); y = N[:, 0]
    chk(abs(y[0] - NIT_TOP[d]) < 1e-6 and abs(y[-1] - TUN[d]) < 1e-6, f'nitride y range {d}')
    for T in (300, 77):
        for st in ('PGM', 'ERS'):
            nt = col(hn, N, f'nt_after_{st}_{T}K (cm-3)'); ntp = col(hn, N, f'nt_{st}_pulse_end_{T}K (cm-3)')
            s = np.trapezoid(nt, y * 1e-7); sp = np.trapezoid(ntp, y * 1e-7)
            Qr = log(src(d, T, f'{d}_{st}_nt_*.log'))[3000][0]
            cen = np.trapezoid(nt * (TUN[d] - y), y) / np.trapezoid(nt, y) if s > 0 else np.nan
            print(f'  {d:5s} {st} {T:3d} K  int nt dy {s:.3e} cm-2 (q*int*1um^2 {q*s*1e-8:.3e} C vs read |Q| {abs(Qr):.3e}, ratio {q*s*1e-8/abs(Qr):.3f})  '
                  f'pulse end {sp:.3e}  centroid from tunnel oxide {cen:.2f} nm')
        for pulse, Vg in (('Program', 16.0), ('Erase', -12.0)):
            hb, Bd = txt(f'{Z}/05_Band_diagram/Band_{d}_during_{pulse}.txt'); hf, F = txt(f'{Z}/06_Electric_field/Field_{d}_during_{pulse}.txt')
            yb = Bd[:, 0]; chk(np.array_equal(yb, F[:, 0]), f'y band=field {d}{pulse}')
            Ec, Ev = Bd[:, hb.index(f'Ec_{T}K (eV)')], Bd[:, hb.index(f'Ev_{T}K (eV)')]
            Efn = Bd[:, hb.index(f'Efn_{T}K (eV)')]; Efp = Bd[:, hb.index(f'Efp_{T}K (eV)')]; E = F[:, hf.index(f'E_magnitude_{T}K (MV/cm)')]; Ey = F[:, hf.index(f'Ey_{T}K (MV/cm)')]
            blk = (yb >= BLK_TOP[d]) & (yb <= NIT_TOP[d]); si = yb > 0
            # band gaps (first node of each layer), gate barrier, field = dEc/dy in the blocking oxide
            gap = lambda m: (Ec - Ev)[m][len(Ec[m]) // 2]
            nit = (yb > NIT_TOP[d]) & (yb < TUN[d]); tun = (yb > TUN[d]) & (yb < 0)
            slope = np.polyfit(yb[blk][1:-1], Ec[blk][1:-1], 1)[0] * 1e7 / 1e6        # eV/nm -> MV/cm
            barrier = Ec[0] + Vg
            # Gauss: eps_blk*E_blk - eps_tun*E_tun = q*int(rho) over the nitride (C/cm2), sign: electrons trapped -> more field on gate side
            eb, en, et = EPS[d]
            Eb = np.median(Ey[blk][1:-1]); Et = np.median(Ey[tun]); dD = (eb * Eb - et * Et) * 1e6 * e0
            ntp = col(hn, N, f'nt_{"PGM" if pulse == "Program" else "ERS"}_pulse_end_{T}K (cm-3)'); qn = q * np.trapezoid(ntp, y * 1e-7)
            print(f'     {pulse:7s} {T:3d} K: Eg blk/nit/tun/Si {gap(blk):.3f}/{gap(nit):.3f}/{gap(tun):.3f}/{gap(si):.3f} eV  gate barrier {barrier:.3f} (phi-chi {PHI[d]-0.9:.2f})  '
                  f'|E| blk {np.median(E[blk][1:-1]):.3f} vs dEc/dy {abs(slope):.3f} MV/cm  max|QFL| {np.nanmax(np.abs(np.r_[Efn, Efp])):.1e}  Gauss dD/q {abs(dD)/q:.3e} vs int nt {qn/q:.3e} cm-2')
            chk(abs(abs(slope) - np.median(E[blk][1:-1])) < 0.01 * np.median(E[blk][1:-1]) + 1e-3, f'field vs band slope {d}{T}{pulse}')
            chk(abs(barrier - (PHI[d] - 0.9)) < 0.05, f'gate barrier {d}{T}{pulse}')
            inside = yb < -1e-6
            chk(np.all(np.isnan(Efn[inside])) and np.all(np.isnan(Efp[inside])), f'QFL in stack {d}{T}{pulse}')
            chk(np.nanmax(np.abs(np.r_[Efn, Efp])) < 1e-3, f'QFL value {d}{T}{pulse}')
print('PROBLEMS:', bad if bad else 'none')
