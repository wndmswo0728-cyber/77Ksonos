# Before DIAG_PF6: new facts from the existing DIAG_HF / DIAG_HF4 files (ATLAS-only, verified)

## 1. netcharge = q (int pt - int nt) over the nitride, and the trapped HOLES grow with PF on
Integration of the .str fields over the nitride: 169 = nt (trapped electrons), 168 = pt (trapped holes). This reproduces the log
netcharge to 5 digits; for example, PFon at 10 ms gives -2.09196e-14 against the log value -2.09198e-14.

| run | t | q int nt (C/um) | q int pt | q(pt - nt) | free holes q int p |
|---|---|---|---|---|---|
| no emission | 10 us / 1 ms / 10 ms | 2.2530 / 2.7420 / 3.8297e-14 | 1.551e-16 (constant) | -2.2375 / -2.7265 / -3.8141e-14 | ~0 |
| PF on | 10 us / 1 ms / 10 ms | 2.2466 / 2.2433 / 2.3039e-14 | 3.88e-16 / 2.33e-15 / 2.12e-15 | -2.2078 / -2.0105 / -2.0920e-14 | 2.4e-23 / 1.8e-19 / 2.5e-16 |
| B1 | 10 us / 1 ms / 10 ms | 2.2486 / 2.4847 / 2.4911e-14 | 3.88e-16 / 2.35e-15 / 2.25e-15 | | 1.7e-16 at 10 ms |
| B3 | 10 us / 1 ms / 10 ms | 2.2550 / 2.9650 / 4.1544e-14 | 3.62e-16 / 2.07e-15 / 1.76e-15 | | |

Start values: q int nt = 2.24453e-14 and q int pt = 1.551e-16. pt stays constant without emission.

- **Holes appear only when PF is on.** About 1.2e13 holes/cm2 are created by 1 ms, yet the hole currents in and out are
  ~1e-23..1e-63 A/um. Without emission the hole count is constant.
- **In the first 10 us, most of the "stored-charge loss" is hole build-up** (+2.3e-16 C/um), not electron loss. Trapped electrons
  rise by only 2e-17 while 8.9e-17 is injected.
- **Electrons are still lost.** By 10 ms 1.49e-13 C/um of electrons were injected and trapped electrons grew by 5.9e-16.
- **Free holes pile up at the tunnel-side nitride node:** 9.5e18 cm^-3 (B1 at 10 ms), with pt = NT.P = 1e19 in the three rows next to
  the tunnel oxide.
- **HOLE.DEPTH was my addition.** The team originals (atlas/original_300K) have no pf.nitride (TAU.N = 1e-4 s) and no HOLE.DEPTH.
  hole.depth=@Enit (1.2 eV) was added with PF because PF with NT.P > 0 needs it. The team TANOS_Retention.in uses nt.p=0.

## 2. The early loss is not a time-integration error
In PFon, the rate of netcharge change plus injection is 2.57 / 2.58 / 2.66 / 3.05e-11 A/um in the windows 1e-9..1e-8, 1e-8..1e-7,
1e-7..1e-6 and 1e-6..1e-5 s. The step sizes in these windows range from 4e-11 to 3.3e-6 s. The rate does not scale with the step,
so the loss comes from a rate term in the solved equations.

## Tests (not run): atlas/V4/DIAG_PF6/TANOS/300 (make_diag_pf6.py)
All tests LOAD the V4 TANOS 300 K Program state, apply +12 V and hold to 10 ms. Each makes one change.

| deck | change | question |
|---|---|---|
| CAPLO | no-emission deck, sigmat.n 1e-14 -> 1e-17 | do electrons vanish at the Al2O3-side nitride node WITHOUT any PF (L2 independent of PF)? |
| PFB3 | pf.barrier=3.0 | electron PF off, hole PF on: are electrons lost / holes created? |
| HD3 | hole.depth=3.0 | hole PF off, electron PF on |
| NOHT | nt.p=0 | no hole-trap system. The LOADed pt is then not used, so netcharge starts at -2.2445e-14 instead of -2.2290e-14 |
| RATE | PF on to 1 ms, then dt.max 1e-8 to 1.001 ms + .str | per-node trap rate (difference of the two .str / 1e-6 s) vs SONOS.RATES 832 and Eq. 3-590 |

# DIAG_PF6 RESULTS (ATLAS-only, verified; user upload 2026-11-30, includes the DeckBuild rto.xml run outputs)

## Charge balance, +12 V hold from the V4 TANOS 300 K Program state
| run | change | Q(10 ms) (C/um) | retained = -dQ / injected | other |
|---|---|---|---|---|
| PF on (ref) | - | -2.09198e-14 | -0.009 | holes +2.0e-15 C/um |
| no emission (ref) | ^pf.nitride, tau removed | -3.81417e-14 | 0.980 | |
| PFB3 | pf.barrier=3.0 | -3.81417e-14 | 0.980 | identical to no emission, to all printed digits |
| HD3 | hole.depth=3.0 | -2.03897e-14 | -0.012 | holes still created (+2.75e-15 by 1 ms) |
| NOHT | nt.p=0 | -2.28824e-14 | 0.006 | no holes; electrons still lost |
| CAPLO | no emission, sigmat.n 1e-13 -> 1e-17 | -2.56125e-14 | 0.054 | electrons leave through the blocking insulator: integral 5.41e-14 of 6.13e-14 injected |

(The deck variable xs resolves to sigmat.n = 1e-13 cm2 in the run output, not 1e-14.)

Readings:
- **The electron loss needs electron PF emission.**
  - PFB3 switches electron PF emission off and equals the no-emission run exactly.
  - HD3 (hole PF off) and NOHT (no hole traps) still lose the electrons.
- **The hole build-up also needs electron PF emission and hole traps.**
  - HD3 still creates holes; PFB3 and NOHT do not.
  - The mechanism is not identified.
- **Without PF the Al2O3-side node is not an absorber.** In CAPLO the electrons that reach it pile up (n 2.2e14 cm^-3 at the
  top node), and the top row fills to 5e19. They then leave through the blocking insulator as a counted current: injected
  6.13e-14 = stored 3.3e-15 + blocking 5.41e-14 (94 %). The terminal current sum is ~0.

## RATE: what the equations do at small time steps (1 ms -> 1.001 ms, steps 8.7e-9..3.1e-8 s)
- Trapped electrons +1.532e-17 C/um, injected +1.534e-17 C/um: **99.9 % conserved**. Holes +1.4e-18 C/um.
- Per nitride row (x = 1.5 um, rate.py):
  - the trap rate d(nt)/dt equals SONOS.RATES 832 within the 1 us difference accuracy;
  - the emission rate (capture - d(nt)/dt)/nt equals Eq. 3-590 (PF.B 1e13, eps 7.5 eps0) within 1 %, from 3.4e2 /s (4.3 MV/cm)
    to 2.2e5 /s (7.2 MV/cm).
  - v_th from the no-emission run: 1.587e7 cm/s.
- The same state with the default steps (1.1e-4..4.3e-4 s) keeps < 1 %. **The loss is a time-step effect, not the PF formula.**

## Step-size dependence (NOHT log, no hole traps, steps grouped by size)
| dt | retained |
|---|---|
| < 1e-9 s | 0.999 |
| 1e-9..1e-8 s | 0.997 |
| 1e-8..1e-7 s | 0.975 |
| 1e-7..1e-6 s | 0.745 |
| 1e-6..1e-5 s | 0.006 |
| >= 1e-5 s | ~0 |

The largest PF rate is 2.2e5 /s, so the loss sets in at emission rate x dt ~ 0.01-0.1.

## Convergence residual (rto.xml, no new run)
At accepted steps the electron-continuity RHS is 10^-13.3 A/m (PF on, 9.8 ms). These steps are accepted by the X norm; the RHS
criterion is 5e-18. A missing flux of ~7e-7 A/m per top node would appear in that norm. The loss is therefore not an unconverged
residual.

## NOX/NOX2 explained (rto.xml)
Every "^xnorm" METHOD line printed "Must specify either XNORM, RHSNORM, RXNORM or BOTHNORM in method statement", and the RHS criterion
stayed 5e-18. The manual way to request RHS-only convergence is RHSNORM (with CR.TOL). Not needed any more.

## Correction: the fresh +16 V Program without emission is also not fully conserving
DIAG_PF PFoff (fresh device, +16 V):
- Trapped electrons at 1 us are 1.876e-14 C/um against 2.339e-14 injected (step-end integration), i.e. 80 %.
- Window by window, the trapezoid and step-end integrations bracket 0.57-0.86 for steps >= 1e-8 s.
- The capture rate sigma*v*n reaches 1e7 /s in the rows that are filling (n up to 6e12 cm^-3 at 1 us).

So the loss appears whenever an occupancy changes within a step, with capture or emission, PF or not. The earlier statement
"PF off conserves 98 %" holds for the slow +12 V hold from a programmed state, not for the fresh Program.

At +16 V the PF rate reaches 7e6..1.4e7 /s (DIAG_PF PFon .str). A step limit of rate x dt ~ 0.01 would need dt ~1e-9 s. That is
~1e5 steps for 100 us at ~8 s per step, which is not practical. Hence the QUASI test (atlas/V4/DIAG_PF7, not run).
