"""Write the V5 decks atlas/V5/<DEV>/<T>/<DEV>_<T>K.in (SONOS, TANOS, TANS; 300 K and 77 K differ only in `set temp`).

One .in file = two ATLAS parts:
  part 1 (gate stack as semiconductors, as the team decks): initial state -> Program -> Erase, states saved at 0 V;
  part 2 (second `go atlas`, gate stack as insulators in the header): static reads of the three saved states.

Changes vs the V4 deck (atlas/V4/<DEV>/<T>/<DEV>_<T>K.in), and why (problem numbers of atlas/PE_ISSUES_TEAM_KO.md):
  1. FERMIDIRAC in silicon (MODELS MATERIAL=silicon) in part 1 (problem 1: without it the 77 K injection is 6x too low); FD on
     all regions gave a non-physical hole current at 300 K (SONOS PD50, 2026-12-01), so the stack stays Boltzmann.
  2. No emission during the pulses: ^pf.nitride in the Program/Erase transients and tau.n/tau.p removed (problem 2: with
     pf.nitride ATLAS loses trapped electrons at 300 K; with pf.nitride off and tau.n kept ATLAS would emit at 1e4 /s at both T).
  3. Pulse holds with D50 steps (dt.max = end of the time decade / 50, ~45 steps per decade) instead of the V4 hold METHODs
     (problem 5: the V4 steps, ~0.4 x elapsed time, underestimated the Program charge by 5-11 %). D100 would take ~40 % longer
     (77 K full deck ~13-14.5 h vs ~9.5-10.5 h); user decision 2026-12-01: D50, step error checked with the PD50/PD100 decks.
     1 us at 0 V after each pulse with dt.max 1e-8 s (V4: 1e-3 s).
  4. Erase continues from the Program state in the same transient run (no LOAD + static solve; with FERMIDIRAC that gave NaN at
     77 K, V5T_R2GO_SONOS_77K run of 2026-11-30). The erase ramp and holds use RELATIVE times.
  5. Reads in part 2 with the stack as insulators in the header (problem 3: reads inside part 1 shift VT; the insulator-header
     read reproduced the team 300 K reads, V3 SONOS_READ). Reads as in V3/V4 (no FERMIDIRAC, team ranges, small drain steps).
  6. SONOS.CURR in the transient logs (tunnel-oxide and blocking currents, to check the hole runaway of problem 4).
  7. Extra .str at the end of each pulse with the gate still at +16 V / -12 V (<DEV>_PGM_pulse_*, <DEV>_ERS_pulse_*): the team
     decks saved their PGM/ERS .str there (band diagram and current density during the pulse); V3-V5 had only the 0 V saves.
  8. TANOS PGM read 2 -> 9 V (team 1 -> 8 V): the V5 300 K PGM VT (7.55 V) was near the end of the team range.

Usage: python3 make_v5.py   (run in atlas/V5)
"""
import os

V4 = '../V4/{dev}/{t}/{dev}_{t}K.in'
TAU = ' tau.n=1.0e-4 tau.p=1.0e-4'
M_OFF = 'models srh ^pf.nitride temperature=@temp'
# FERMIDIRAC only in silicon (2026-12-01): with FD on every region (all stack materials too) the 300 K SONOS Program (PD50) showed
# a non-physical hole current through the tunnel oxide from 3.3 us on (sign changes, charge jumps, 5x more steps); at 77 K a LOAD +
# static solve with FD gave NaN. FD is needed for the inversion electrons in silicon (problem 1); the stack layers are wide-gap
# 'semiconductors' only for DYNASONOS, so they keep Boltzmann statistics. MODELS MATERIAL=: manual 22.38.
M_FD = 'models material=silicon fermidirac temperature=@temp'
HOLD0 = 'method dt.max=1e-3 dt.min=1e-25 cx.tol=1e-4'
OUT = 'output qfn qfp con.band val.band Band.param t.quantum'
PULSE = ['# state at the end of the pulse with the gate still at the pulse voltage (the team decks saved PGM/ERS here): band diagram',
         '# and current density during the pulse in TonyPlot; the reads use the 0 V state saved after the fall edge']


def f(x):
    m, e = f'{x:.1e}'.split('e')
    return f'{m}e{int(e)}'


N_FULL = 50   # step setting of the full decks (D50)


def dsched(n, t_end, t0=1e-9):
    """D<n>: [(dt.max, segment start, segment end)] from t0 to t_end, dt.max = end of the time decade / n."""
    out = []
    for e in (1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3):
        if t0 >= t_end * (1 - 1e-9):
            break
        stop = min(e, t_end)
        out.append((e / n, t0, stop))
        t0 = stop
    return out


def deck(dev, t):
    v4 = open(V4.format(dev=dev, t=t)).read().split('\n')
    assert v4[28] == f'set temp={t}'
    k = next(i for i, l in enumerate(v4) if l.startswith('probe name=netcharge'))
    i_init = v4.index('######## init_ structure####')
    i_pgm = v4.index('#################### PROGRAM #######################')
    i_h0 = v4.index(HOLD0, i_pgm)
    i_tp = v4.index('solve tstop=@TPGM proj')
    i_vp = v4.index('#################### Vt after PGM ################## ')
    i_ers = v4.index('#################### Erase #########################')
    i_te = v4.index('solve tstop=@TERS proj')
    i_ve = v4.index('#################### Vt after ERS #################')
    i_rd = next(i for i, l in enumerate(v4) if l.startswith('######## initial read'))
    name = v4[v4.index('#################### Vt after PGM ################## ') + 3]
    assert name.startswith('save outf=')

    # ---------------- part 1 ----------------
    h = v4[:k + 1]
    h[7] = f'# {dev} {t} K V5: part 1 Program + Erase (stack as semiconductors), part 2 static reads (stack as insulators).'
    h[8] = '# Generated by atlas/V5/make_v5.py from atlas/V4/{0}/{1}/{0}_{1}K.in; changes and reasons: docstring of make_v5.py'.format(dev, t)
    im = [i for i, l in enumerate(h) if l.startswith('models ')]
    ic = [i for i, l in enumerate(h) if l.startswith('nitridecharge ')]
    assert len(im) == 1 and len(ic) == 1 and TAU in h[ic[0]] and im[0] < ic[0]
    # nitridecharge first: the MODELS insertion below shifts the later line numbers (bug until 2026-12-01: the old order edited
    # the CONTACT line instead, so tau.n/tau.p stayed in every V5 deck)
    i = ic[0]
    h[i:i + 1] = ['# tau.n/tau.p removed: no emission in the pulses (with pf.nitride off ATLAS would use 1/TAU.N = 1e4 /s at every T)',
                  h[i].replace(TAU, '')]
    h[im[0]:im[0] + 1] = ['models srh temperature=@temp', '# Fermi-Dirac statistics in silicon only (see make_v5.py)', M_FD]

    init = v4[i_init:i_pgm]
    assert init[1] == 'models srh temperature=@temp'

    pgm = v4[i_pgm:i_h0]
    pgm[pgm.index('models srh pf.nitride temperature=@temp')] = M_OFF
    lg = next(i for i, l in enumerate(pgm) if l.startswith('log outf=TRNS_PGM'))
    pgm[lg] = pgm[lg] + ' sonos.curr'
    pgm += [f'# hold with D{N_FULL} steps (dt.max = end of the time decade / {N_FULL}); replaces the V4 hold METHODs']
    for dtmax, a, b in dsched(N_FULL, 1e-4):
        pgm += [f'method dt.max={f(dtmax)} dt.min=1e-25 cx.tol=1e-4', f'solve tstop={f(b)} proj']
    assert '_PGM_nt_' in name
    pgm += PULSE + [OUT, name.replace('_PGM_nt_', '_PGM_pulse_nt_')]
    fall = v4[i_tp + 1:i_vp]
    j = fall.index('method dt.max=1e-3 dt.min=1e-25')
    fall[j:j + 1] = ['# 1 us at 0 V: dt.max 1e-8 s (V4: 1e-3 s)', 'method dt.max=1.0e-8 dt.min=1e-25 cx.tol=1e-4']
    vp = v4[i_vp:i_ers]

    ers = ['#################### Erase #########################',
           '# continues from the Program state at 0 V in the same transient run (no LOAD + static solve: with FERMIDIRAC',
           '# that gave NaN at 77 K); RELATIVE times',
           M_OFF]
    lg = next(l for l in v4[i_ers:i_te] if l.startswith('log outf=TRNS_ERS'))
    ers += [lg + ' sonos.curr',
            '# itlimit=50: team TANOS.in/TANS.in (method dt.min=1.0e-15 itlimit=50 before the erase); dt.min stays 1e-25',
            'method dt.max=5e-12 dt.min=1e-25 cx.tol=1e-4 itlimit=50',
            'solve vcgate=$ecgate ramptime=1e-9 tstep=1e-12 tstop=1e-9 relative',
            f'# hold with D{N_FULL} steps, relative segments (segment ends 10 ns, 100 ns, 1 us, 10 us, 100 us, 500 us after the start)']
    for dtmax, a, b in dsched(N_FULL, 5e-4):
        ers += [f'method dt.max={f(dtmax)} dt.min=1e-25 cx.tol=1e-4', f'solve tstop={f(b - a)} relative proj']
    ename = next(l for l in v4[i_ve:i_rd] if l.startswith('save outf='))
    assert '_ERS_nt_' in ename
    ers += PULSE + [OUT, ename.replace('_ERS_nt_', '_ERS_pulse_nt_')]
    efall = v4[i_te + 1:i_ve]
    j = efall.index(HOLD0)
    assert efall[j + 1] == 'solve tstop=1e-6 relative proj'
    efall[j:j + 1] = ['# 1 us at 0 V: dt.max 1e-8 s (V4: 1e-3 s)', 'method dt.max=1.0e-8 dt.min=1e-25 cx.tol=1e-4']
    ve = v4[i_ve:i_rd]
    part1 = h + [''] + init + pgm + fall + vp + ers + efall + ve

    # ---------------- part 2 ----------------
    h2 = v4[5:k + 1]
    assert h2[0] == 'go atlas simflags="-160 -P 6"'
    h2[2] = f'# {dev} {t} K V5 part 2: static reads of the states saved in part 1, gate stack as insulators in the header.'
    h2[3] = '# (a fresh ATLAS run: the V4 reads inside the Program/Erase run shifted VT; V3 SONOS_READ form, verified at 300 K)'
    n = 0
    for i, l in enumerate(h2):
        if l.startswith('material material=') and ' semiconductor ' in l:
            h2[i] = l.replace(' semiconductor ', ' insulator ', 1)
            n += 1
    assert n == 3, n
    rd = [l for l in v4[i_rd:v4.index('quit')]
          if not (l.startswith('material material=') and l.endswith(' insulator'))
          and l != '# gate stack as insulators for the static read (manual p.318)']
    assert sum(l.startswith('load infile=') for l in rd) == 3
    if dev == 'TANOS':   # PGM read 2 -> 9 V instead of the team 1 -> 8 V (user, 2026-12-01: V5 300 K PGM VT 7.55 V near the end)
        for old, new in (('######## PGM read: team range 1 -> 8 V ########',
                          '######## PGM read: 2 -> 9 V (team range 1 -> 8 V; widened: PGM VT near 8 V) ########'),
                         ('solve vcgate=0 vstep=0.1 name=cgate vfinal=1', 'solve vcgate=0 vstep=0.1 name=cgate vfinal=2'),
                         ('solve vcgate=1 vstep=0.1 name=cgate vfinal=8', 'solve vcgate=2 vstep=0.1 name=cgate vfinal=9')):
            assert rd.count(old) == 1, old
            rd[rd.index(old)] = new
    part2 =['', '######################## part 2: reads ########################'] + h2 + [''] + rd
    nc = [l for l in part1 if l.startswith('nitridecharge ')]
    assert len(nc) == 1 and 'tau.' not in nc[0], nc
    return '\n'.join(part1 + part2 + ['quit', ''])


def step_check(dev, t, n):
    """<DEV>_<T>K_PD<n>.in = part 1 of the V5 deck up to the end of the Program hold with D<n> steps; no saves.
    PD50 = exactly the Program of the V5 deck (D50); PD100 = same with steps 2x smaller. The difference of Q(100 us) between the two
    is about the step error of D100, and the error of D50 is about twice that (first-order time integration)."""
    lines = deck(dev, t).split('\n')
    i0 = next(i for i, l in enumerate(lines) if l.startswith('# hold with D'))
    i1 = lines.index('solve tstop=1.0e-4 proj')
    hold = [f'# hold with D{n} steps (dt.max = end of the time decade / {n})']
    for dtmax, a, b in dsched(n, 1e-4):
        hold += [f'method dt.max={f(dtmax)} dt.min=1e-25 cx.tol=1e-4', f'solve tstop={f(b)} proj']
    out = lines[:i0] + hold + ['log off', '', 'quit', '']
    out[7] = f'# {dev} {t} K step check PD{n}: Program of the V5 deck (to 100 us) with D{n} steps; no saves.'
    out = [l for l in out if not l.startswith('save outf=')]
    out = [l.replace('log outf=TRNS_PGM_', f'log outf=TRNS_PGM_D{n}_') for l in out]
    return '\n'.join(out)


if __name__ == '__main__':
    for dev in ('SONOS', 'TANOS', 'TANS'):
        for t in (300, 77):
            os.makedirs(f'{dev}/{t}', exist_ok=True)
            open(f'{dev}/{t}/{dev}_{t}K.in', 'w').write(deck(dev, t))
            for n in (50, 100):
                open(f'{dev}/{t}/{dev}_{t}K_PD{n}.in', 'w').write(step_check(dev, t, n))
