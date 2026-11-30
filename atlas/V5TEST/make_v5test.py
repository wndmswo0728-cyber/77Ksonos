"""Write the V5 preparation tests (atlas/V5TEST/<DEV>/<T>/V5T_*.in) from the V4 decks.

Decision (2026-11-30): Program/Erase pulses WITHOUT Poole-Frenkel emission (^pf.nitride and tau.n/tau.p removed, i.e. no
emission), retention keeps PF. Problems and evidence: atlas/PE_ISSUES_TEAM_KO.md. Plan, run folders and pass criteria:
atlas/V5TEST/README_KO.md.

Physics in every P/E test (V5 candidate) = V4 deck with:
  - FERMIDIRAC on every MODELS line (problem 1);
  - NITRIDECHARGE without tau.n/tau.p (with pf.nitride off ATLAS would use the constant 1/TAU.N = 1e4 /s at both T);
  - ^pf.nitride on the pulse MODELS lines (except E_REF_ON, the PF-on partner of E_REF_OFF);
  - SONOS.CURR in the transient logs, SONOS.RATES in the saved structures.
Time steps of the pulse holds (problem 5) replace the V4 hold METHODs (dt.min forced to 1e-8 / 1e-7 / 1e-6 s there):
  REF   dt.max 1e-11 s (1-10 ns), 1e-10 s (10-100 ns), 1e-9 s (after 100 ns)          -> converged reference
  DTS   dt.max = (end of the time decade) / 200, e.g. 5e-9 s for 0.1-1 us              -> V5 candidate
  DTS2  dt.max = (end of the time decade) / 400                                          -> convergence check of DTS
The ramps (1 ns) are those of V4. DTS/DTS2 also limit the 1 us hold at 0 V after a pulse (V4: dt.max 1e-3) to 1e-8 / 5e-9 s.

Tests:
  TANOS/<T>/V5T_P_{REF,DTS,DTS2}_TANOS_<T>K.in   fresh-device Program (+16 V); REF to 1 us, DTS/DTS2 to 100 us.  Run anywhere.
  TANOS/<T>/V5T_E_{REF_OFF,DTS}_TANOS_<T>K.in    Erase (-12 V) from the V4 TANOS Program state (LOAD); REF_OFF to 2 us (300 K)
                                                  or 1 us (77 K), DTS to 500 us.  Run in the V4 TANOS <T> folder.
  TANOS/300/V5T_E_REF_ON_TANOS_300K.in           = E_REF_OFF with pf.nitride on in the Erase transient (only change).
  SONOS/<T>/V5T_R2GO_SONOS_<T>K.in               read in a 2nd and 3rd `go atlas` part of the same file (problem 3).
                                                  Run in the V4 SONOS <T> folder.
  TANS/<T>/V5T_PE_DTS_TANS_<T>K.in               full TANS Program + Erase with DTS steps (problem 8). Run anywhere.
  TANOS/300/V5T_{P,E}_PFTAIL_TANOS_300K.in       = P_DTS / E_DTS (unchanged up to the pulse end) + at the pulse voltage 0.2 us
                                                  without emission (control) and 2 us with PF ON at dt.max 1e-9 s: is the
                                                  no-emission state after a LONG pulse far from the PF state? At 300 K these
                                                  replace P_DTS / E_DTS (not written there).
The 300 K and 77 K decks of a test differ only in `set temp` (P_DTS/E_DTS at 77 K = PFTAIL at 300 K without the tail).

Usage: python3 make_v5test.py   (run in atlas/V5TEST)
"""
import os

V4 = '../V4/{dev}/{t}/{dev}_{t}K.in'
V3READ = '../V3/SONOS/{t}/SONOS_READ_{t}K.in'
NAME = {'TANOS': '_nt_$Nnit|_Et_$Enit|_Tbox_$Tbox|_Nsub_$Nsub|_toxide_Al2O3|_cwf_$cwf|_temp_$temp|',
        'TANS': '_nt_$Nnit|_Et_$Enit|_Tbox_$Tbox|_Nsub_$Nsub|_toxide_Al2O3|_cwf_$cwf|_temp_$temp|',
        'SONOS': '_nt_$Nnit|_Et_$Enit|_Tbox_$Tbox|_Nsub_$Nsub|_toxide_$toxide|_cwf_$cwf|_temp_$temp|'}
TAU = ' tau.n=1.0e-4 tau.p=1.0e-4'
OUT = 'output qfn qfp con.band val.band Band.param t.quantum'
M_STATIC = 'models srh fermidirac temperature=@temp'
M_OFF = 'models srh ^pf.nitride fermidirac temperature=@temp'
M_ON = 'models srh pf.nitride fermidirac temperature=@temp'
V4_HOLD0 = 'method dt.max=1e-3 dt.min=1e-25 cx.tol=1e-4'


def f(x):
    """1e-08 -> 1.0e-8"""
    m, e = f'{x:.1e}'.split('e')
    return f'{m}e{int(e)}'


def schedule(kind, t_end):
    """[(dt.max, tstop)] from 1 ns to t_end."""
    ends = [1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3]
    out, t0 = [], 1e-9
    for e in ends:
        if t0 >= t_end * (1 - 1e-9):
            break
        stop = min(e, t_end)
        if kind == 'REF':
            dtmax = {1e-8: 1e-11, 1e-7: 1e-10}.get(e, 1e-9)
        else:
            dtmax = e / (200 if kind == 'DTS' else 400)
        out.append((dtmax, stop))
        t0 = stop
    return out


def nsteps(sch, t0=1e-9):
    n = 0
    for dtmax, stop in sch:
        n += (stop - t0) / dtmax
        t0 = stop
    return int(round(n))


def hold(kind, t_end, saves, savename):
    """METHOD/SOLVE lines of a pulse hold; saves = {tstop: label}."""
    out = [f'# hold with {kind} steps (atlas/V5TEST/make_v5test.py); the V4 hold METHODs (dt.min 1e-8/1e-7/1e-6 s) are not used']
    for dtmax, stop in schedule(kind, t_end):
        out += [f'method dt.max={f(dtmax)} dt.min=1e-25 cx.tol=1e-4', f'solve tstop={f(stop)} proj']
        for ts, lab in saves.items():
            if abs(ts - stop) < 1e-12 * ts:
                out += [savename.format(lab=lab)]
    # saves inside a decade (e.g. 2 us)
    return out


def header(dev, t, comment):
    v4 = open(V4.format(dev=dev, t=t)).read().split('\n')
    assert v4[28] == f'set temp={t}'
    k = next(i for i, l in enumerate(v4) if l.startswith('probe name=netcharge'))
    h = v4[:k + 1]
    h[7] = comment
    h[8] = '# Generated by atlas/V5TEST/make_v5test.py from atlas/V4/{0}/{1}/{0}_{1}K.in; plan: atlas/V5TEST/README_KO.md'.format(dev, t)
    im = [i for i, l in enumerate(h) if l.startswith('models ')]
    ic = [i for i, l in enumerate(h) if l.startswith('nitridecharge ')]
    assert len(im) == 1 and len(ic) == 1 and h[im[0]] == 'models srh temperature=@temp' and TAU in h[ic[0]]
    h[im[0]] = M_STATIC
    i = ic[0]
    h[i:i + 1] = ['# tau.n/tau.p removed: no emission in the pulses (with pf.nitride off ATLAS would use 1/TAU.N = 1e4 /s at every T)',
                  h[i].replace(TAU, '')]
    return h


def v4_block(dev, t, start, stop):
    v4 = open(V4.format(dev=dev, t=t)).read().split('\n')
    i0 = v4.index(start)
    i1 = v4.index(stop, i0)
    return v4[i0:i1]


def p_test(kind, t):
    dev, nm = 'TANOS', NAME['TANOS']
    t_end = 1e-6 if kind == 'REF' else 1e-4
    saves = {1e-7: '100ns', 1e-6: '1us'} if kind == 'REF' else {1e-6: '1us', 1e-5: '10us', 1e-4: '100us'}
    h = header(dev, t, f'# V5 test P_{kind}: fresh TANOS {t} K Program (+16 V) with FD, no emission, {kind} hold steps to {f(t_end)} s.')
    body = ['', '######## init_ structure (no save) ####', M_STATIC, 'solve init',
            '# SONOS.RATES added to the saved structures', OUT + ' sonos.rates', '']
    ramp = v4_block(dev, t, '#################### PROGRAM #######################', V4_HOLD0)
    j = ramp.index('models srh pf.nitride temperature=@temp')
    ramp[j] = M_OFF
    lg = next(i for i, l in enumerate(ramp) if l.startswith('log outf=TRNS_PGM'))
    ramp[lg] = f'log outf=V5T_P_{kind}_TANOS{nm}.log sonos.curr'
    body += ramp
    body += hold(kind, t_end, saves, f'save outf=V5T_P_{kind}_TANOS_{{lab}}{nm}.str')
    body += ['log off', '', 'quit', '']
    return '\n'.join(h + body), nsteps(schedule(kind, t_end))


def e_test(kind, pf_on, t):
    dev, nm = 'TANOS', NAME['TANOS']
    tag = f'E_{kind}_{"ON" if pf_on else "OFF"}' if kind == 'REF' else f'E_{kind}'
    t_end = (2e-6 if t == 300 else 1e-6) if kind == 'REF' else 5e-4
    saves = ({1e-7: '100ns', 1e-6: '1us', 2e-6: '2us'} if kind == 'REF' else {1e-6: '1us', 1e-5: '10us', 1e-4: '100us', 5e-4: '500us'})
    what = 'pf.nitride ON in the Erase transient (only difference vs E_REF_OFF)' if pf_on else 'no emission'
    h = header(dev, t, f'# V5 test {tag}: TANOS {t} K Erase (-12 V) from the V4 Program state, FD, {what}, {kind} hold steps to {f(t_end)} s.')
    body = ['', '######## start: V4 TANOS Program state (saved at 0 V; run this deck in the V4 TANOS folder) ########',
            'models srh ^pf.nitride fermidirac temperature=@temp',
            f'load infile=TANOS_PGM{nm}.str master', 'solve prev',
            '# SONOS.RATES added to the saved structures', OUT + ' sonos.rates', '',
            '#################### Erase #########################',
            '# absolute times after LOAD (time restarts at 0)',
            M_ON if pf_on else M_OFF,
            f'log outf=V5T_{tag}_TANOS{nm}.log sonos.curr',
            '# erase ramp as in V4 (itlimit=50 from the team TANOS.in)',
            'method dt.max=5e-12 dt.min=1e-25 cx.tol=1e-4 itlimit=50',
            'solve vcgate=$ecgate ramptime=1e-9 tstep=1e-12 tfinal=1e-9']
    sch = schedule(kind, t_end)
    body.append(f'# hold with {kind} steps (atlas/V5TEST/make_v5test.py); the V4 hold METHODs (dt.min 1e-8/1e-7/1e-6 s) are not used')
    for dtmax, stop in sch:
        body += [f'method dt.max={f(dtmax)} dt.min=1e-25 cx.tol=1e-4', f'solve tstop={f(stop)} proj']
        for ts, lab in saves.items():
            if abs(ts - stop) < 1e-12 * ts:
                body.append(f'save outf=V5T_{tag}_TANOS_{lab}{nm}.str')
    body += ['log off', '', 'quit', '']
    return '\n'.join(h + body), nsteps(sch)


def pf_tail(which, t=300):
    """PFTAIL: the DTS test (no emission over the whole long pulse) + at the end of the pulse, still at the pulse voltage:
    0.2 us more without emission (control) and then 2 us with pf.nitride ON at dt.max 1e-9 s (converged with PF, DIAG_PF8).
    Question: how far is the no-emission state at the end of a LONG pulse (100 us / 500 us, vs 1-5 us in Hur 2023) from the
    state with PF? Rows with emission times > 2 us relax only partly in the tail (lower bound for them)."""
    nm = NAME['TANOS']
    if which == 'P':
        txt, n = p_test('DTS', t)
        base, old, new = 1e-4, 'V5T_P_DTS_', 'V5T_P_PFTAIL_'
    else:
        txt, n = e_test('DTS', False, t)
        base, old, new = 5e-4, 'V5T_E_DTS_', 'V5T_E_PFTAIL_'
    lines = txt.replace(old, new).split('\n')
    assert lines[-4:] == ['log off', '', 'quit', '']
    lines = lines[:-4]
    pulse = '+16 V Program' if which == 'P' else '-12 V Erase'
    lines[7] = (f'# V5 test {new[4:-1]}: = {old[4:-1]} (TANOS {t} K {pulse}, FD, no emission, DTS steps), then at the end of the pulse '
                '0.2 us without emission (control) and 2 us with PF ON at dt.max 1e-9 s.')
    s = lambda x: f'{x:.4e}'
    lines += ['',
              '######## PF tail (pulse voltage kept): how far is the no-emission state at the end of the long pulse from the PF state? ########',
              '# control: 0.2 us more with emission still off, dt.max 1e-9 s (change without PF: injection only)',
              'method dt.max=1.0e-9 dt.min=1e-25 cx.tol=1e-4',
              f'solve tstop={s(base + 0.2e-6)} proj',
              f'save outf={new}TANOS_tailctrl{nm}.str',
              '# PF ON (only change); dt.max 1e-9 s keeps (emission rate <= 1e7 /s) x dt <= 0.01 (converged with PF on, DIAG_PF8)',
              M_ON,
              f'solve tstop={s(base + 0.7e-6)} proj', f'save outf={new}TANOS_tailPF0p5us{nm}.str',
              f'solve tstop={s(base + 1.2e-6)} proj', f'save outf={new}TANOS_tailPF1us{nm}.str',
              f'solve tstop={s(base + 2.2e-6)} proj', f'save outf={new}TANOS_tailPF2us{nm}.str',
              'log off', '', 'quit', '']
    return '\n'.join(lines), n + 2200


def tans_pe(t):
    dev, nm = 'TANS', NAME['TANS']
    v4 = open(V4.format(dev=dev, t=t)).read().split('\n')
    h = header(dev, t, f'# V5 test PE_DTS: TANS {t} K Program + Erase with FD, no emission, DTS hold steps (no reads).')
    i0 = v4.index('######## init_ structure####')
    i1 = next(i for i, l in enumerate(v4) if l.startswith('save outf=TANS_ERS_')) + 1
    b = v4[i0:i1]
    out, n_hold, k = [], 0, 0
    while k < len(b):
        l = b[k]
        if l == 'models srh temperature=@temp':
            out.append(M_STATIC)
        elif l == 'models srh pf.nitride temperature=@temp':
            out.append(M_OFF)
        elif l == 'models srh ^pf.nitride temperature=@temp':
            out.append(M_OFF)
        elif l == OUT:
            out.append(OUT + ' sonos.rates')
        elif l.startswith('log outf=TRNS_'):
            out.append(l.replace('log outf=TRNS_', 'log outf=V5T_PE_DTS_TANS_TRNS_').replace('.log', '.log sonos.curr'))
        elif l.startswith('save outf=TANS_'):
            out.append(l.replace('save outf=TANS_', 'save outf=V5T_PE_DTS_TANS_'))
        elif l.startswith('load infile=TANS_'):
            out.append(l.replace('load infile=TANS_', 'load infile=V5T_PE_DTS_TANS_'))
        elif l == V4_HOLD0 and b[k + 1] == 'solve tstop=1.0e-8 proj':
            # pulse hold: replace up to the solve at TPGM/TERS
            j = next(i for i in range(k, len(b)) if b[i] in ('solve tstop=@TPGM proj', 'solve tstop=@TERS proj'))
            t_end = 1e-4 if b[j].endswith('@TPGM proj') else 5e-4
            out += hold('DTS', t_end, {}, '')
            n_hold += nsteps(schedule('DTS', t_end))
            k = j
        elif l == 'method dt.max=1e-3 dt.min=1e-25' or (l == V4_HOLD0 and b[k + 1] == 'solve tstop=1e-6 relative proj'):
            out += ['# 1 us at 0 V after the pulse: dt.max 1e-8 s (V4: 1e-3) for the trap update (DTS rule)',
                    'method dt.max=1.0e-8 dt.min=1e-25 cx.tol=1e-4']
            n_hold += 100
        else:
            out.append(l)
        k += 1
    assert n_hold > 0 and not any('pf.nitride temperature' in l and '^' not in l for l in out)
    return '\n'.join(h + [''] + out + ['', 'quit', '']), n_hold


def r2go(t):
    nm = NAME['SONOS']
    h = header('SONOS', t, f'# V5 test R2GO: SONOS {t} K reads in a 2nd/3rd `go atlas` part of the same file (problem 3). Run in the V4 SONOS folder.')
    p1 = ['', '######## part 1: stand-in for the P/E part of a V5 file (gate stack as semiconductors, FD, no emission) ########',
          M_STATIC, 'solve init', 'solve prev',
          'models srh ^pf.nitride fermidirac temperature=@temp',
          f'load infile=SONOS_PGM{nm}.str master', 'solve prev',
          '# a short DYNASONOS transient at 0 V, as a V5 file has its P/E transients before the read part',
          f'log outf=V5T_R2GO_part1_SONOS{nm}.log',
          'method dt.max=1.0e-10 dt.min=1e-25', 'solve tstep=1e-12 tfinal=1e-9', 'log off', '']
    rd = open(V3READ.format(t=t)).read().split('\n')
    g = rd.index('go atlas simflags="-160 -P 6"')
    q = rd.index('quit')
    part = rd[g:q]
    p2 = ['######## part 2: = atlas/V3/SONOS/{0}/SONOS_READ_{0}K.in (verified static reads), logs V5T_R2GO_* ########'.format(t)]
    p2 += [l.replace('log outf=STATIC_SONOS_', 'log outf=V5T_R2GO_SONOS_') for l in part]
    p3 = ['', '######## part 3: = part 2 with FERMIDIRAC on every MODELS line (V5 read physics), logs V5T_R2GOFD_* ########']
    n = 0
    for l in part:
        if l.startswith('models '):
            assert l.endswith(' temperature=@temp')
            l = l.replace(' temperature=@temp', ' fermidirac temperature=@temp')
            n += 1
        p3.append(l.replace('log outf=STATIC_SONOS_', 'log outf=V5T_R2GOFD_SONOS_'))
    assert n == 4, n
    return '\n'.join(h + p1 + p2 + p3 + ['', 'quit', ''])


if __name__ == '__main__':
    steps = {}
    for t in (300, 77):
        os.makedirs(f'TANOS/{t}', exist_ok=True)
        os.makedirs(f'SONOS/{t}', exist_ok=True)
        os.makedirs(f'TANS/{t}', exist_ok=True)
        # at 300 K the PFTAIL decks contain the DTS decks unchanged up to the pulse end, so P_DTS/E_DTS are not written there
        for kind in ('REF', 'DTS2') if t == 300 else ('REF', 'DTS', 'DTS2'):
            txt, n = p_test(kind, t)
            open(f'TANOS/{t}/V5T_P_{kind}_TANOS_{t}K.in', 'w').write(txt)
            steps[f'TANOS/{t}/V5T_P_{kind}'] = n
        for kind, on in (('REF', False), ('REF', True)) if t == 300 else (('REF', False), ('DTS', False)):
            txt, n = e_test(kind, on, t)
            tag = f'E_{kind}_{"ON" if on else "OFF"}' if kind == 'REF' else f'E_{kind}'
            open(f'TANOS/{t}/V5T_{tag}_TANOS_{t}K.in', 'w').write(txt)
            steps[f'TANOS/{t}/V5T_{tag}'] = n
        if t == 300:
            for which in ('P', 'E'):
                txt, n = pf_tail(which, t)
                open(f'TANOS/{t}/V5T_{which}_PFTAIL_TANOS_{t}K.in', 'w').write(txt)
                steps[f'TANOS/{t}/V5T_{which}_PFTAIL'] = n
        txt, n = tans_pe(t)
        open(f'TANS/{t}/V5T_PE_DTS_TANS_{t}K.in', 'w').write(txt)
        steps[f'TANS/{t}/V5T_PE_DTS'] = n
        open(f'SONOS/{t}/V5T_R2GO_SONOS_{t}K.in', 'w').write(r2go(t))
    for k, n in steps.items():
        print(f'{k:32s} hold steps ~{n}')
