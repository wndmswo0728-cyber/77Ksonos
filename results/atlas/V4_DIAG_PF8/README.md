# Fine-time-step Program references (DIAG_PF8), TANOS 300 K, +16 V, first 2 us (ATLAS-only, verified)

Decks: atlas/V4/DIAG_PF8/TANOS/300/DIAG_PF8_TANOS_300K_{ON_dt1n, OFF_dt1n, ON_dt100p, ON_dt1n_FD}.in (make_diag_pf8.py).
Each deck is the DIAG_PF fresh-device Program (V4 ramp 0 -> +16 V in 1 ns) with the hold replaced by fixed small steps.

| run | PF | dt.max | reached | steps |
|---|---|---|---|---|
| ON_dt1n | on | 1e-9 s | 2 us | 2074 |
| OFF_dt1n | off (no emission) | 1e-9 s | 2 us | 2074 |
| ON_dt100p | on | 1e-10 s | 0.25 us | 2562 |
| ON_dt1n_FD | on, FERMIDIRAC on the 3 MODELS lines | 1e-9 s | 1.529 us, then "NaN or Inf in SONOS tunnel current" | 1629 (5.7 h) |

The logs are in this folder. The .str files (0.25 / 0.5 / 1 / 2 us) were analysed from the upload and are not stored here.
- pf8.py: integrals over the nitride and the charge balance.
- pf8prof.py: stack profiles at x = 1.5 um.
- strlib.py: .str reader; the 'n k' lines pair with the 'c k+1' lines.

Log columns: 19 netcharge; 15 tunnelling-insulator electron current; 16 blocking electron current; 17 tunnelling-insulator hole current.

## 1. Time-step convergence: dt 1e-9 s is converged to 0.25 % at 250 ns

Q(dt 1e-9) / Q(dt 1e-10), PF on:

| t | 2 ns | 5 ns | 10 ns | 20 ns | 50 ns | 100 ns | 200 ns | 250 ns |
|---|---|---|---|---|---|---|---|---|
| ratio | 0.985 | 0.971 | 0.974 | 0.981 | 0.990 | 0.994 | 0.997 | 0.9975 |

The error peaks at 2.9 % at 5 ns, where injection is fastest. It then shrinks, because a run that has stored less charge has a
higher tunnel-oxide field and injects more.

Charge balance (stored / injected, injected = integral of the tunnelling-insulator electron current):
- dt 1e-10: 0.997 (trapezoid) / 0.998 (step-end) at 250 ns.
- dt 1e-9: 0.973 (trapezoid) / 0.984 (step-end) at 250 ns, rising to 0.981 / 0.989 at 2 us.

Part of the dt 1e-9 imbalance comes from integrating the logged current at 1 ns spacing. The Q comparison above is the direct
accuracy measure.

## 2. PF on vs off at fine steps: nearly equal, and PF on stores MORE charge

| t | 250 ns | 500 ns | 1 us | 1.5 us | 2 us |
|---|---|---|---|---|---|
| Q PF on (C/um) | -1.4195e-14 | -1.7084e-14 | -1.9940e-14 | -2.1606e-14 | -2.2792e-14 |
| Q PF off (C/um) | -1.4188e-14 | -1.7051e-14 | -1.9828e-14 | -2.1404e-14 | -2.2500e-14 |
| on / off | 1.0005 | 1.0019 | 1.0057 | 1.0094 | 1.0130 |

With PF on, the electrons emitted in the high-field rows (6-9 MV/cm, emission 7e6-1.4e7 /s) drift toward the gate and are trapped
again there. No electrons leave the stack: the blocking current is 3.1e-13 A/um against an injection of 2.2e-9 A/um at 2 us.

Moving the charge toward the gate raises the tunnel-oxide field, so injection is higher: 2.332e-14 vs 2.290e-14 C/um by 2 us.
The difference grows with time (0.05 / 0.19 / 0.57 / 1.30 % at 0.25 / 0.5 / 1 / 2 us). Its size at 100 us is not known from these
runs.

The V4 / DIAG_PF result, where the 300 K TANOS Program saturates with PF on (-2.229e-14 C/um at 100 us), is entirely the time-step
artifact. The fine-step PF-on run already passes that value at 2 us (-2.279e-14) and is still rising.

## 3. Default V4 steps vs the fine reference

The default hold steps grow to about 0.4 t.

| t | 6 ns | 10 ns | 18 ns | 65 ns | 100 ns | 170 ns | 0.6 us | 1 us | 1.8 us |
|---|---|---|---|---|---|---|---|---|---|
| default dt (s) | 2.6e-9 | 3.9e-9 | 7.8e-9 | 3.1e-8 | 3.5e-8 | 7.1e-8 | 2.8e-7 | 4.0e-7 | 8.1e-7 |
| Q default / fine, PF on | 0.973 | 0.954 | 0.926 | 0.884 | 0.896 | 0.898 | 0.875 | 0.861 | 0.827 |
| Q default / fine, PF off | 0.973 | 0.955 | 0.927 | 0.890 | 0.905 | 0.914 | 0.933 | 0.946 | 0.956 |

- Up to about 65 ns the error is the same with and without PF (about 11 %). This part is capture-driven: sigma v n reaches about
  1e7 /s in the filling rows.
- After that, the PF-off error shrinks and the PF-on error keeps growing: (emission) x dt = 1e7 /s x 1e-7..1e-6 s >> 1.

## 4. Saturation: none by 2 us

The fine-step PF-on charge grows by the same amount per doubling of time:
- 2.89e-15 C/um (250 -> 500 ns)
- 2.86e-15 (0.5 -> 1 us)
- 2.85e-15 (1 -> 2 us)

That is, it grows linearly in log t. A 2 us reference therefore does not fix the 100 us state.

A 1e-9 s step over the whole 100 us Program would be about 1e5 steps. At the 8-13 s per step seen here, that is about 220-350 h per
run, which is not practical.

## 5. FERMIDIRAC run (ON_dt1n_FD): more injection, a hole runaway, then NaN

- **Injection.** The tunnelling-insulator electron current at 1 ns is 2.11e-6 A/um (5.6x the non-FD run). Q at 1 us is
  -2.577e-14 C/um (non-FD -1.994e-14). This is the DIAG_FD effect.
- **Hole runaway at 172-275 ns.** The hole current through the tunnelling insulator rises from 1e-20 A/um at 172 ns to 4.3e-7 A/um
  at 208 ns, about x2.3 per 1 ns step. It then oscillates (sign change at 264 ns, -1.1e-6 A/um at 272 ns). During this window:
  - The terminal currents change sign.
  - Q jumps: -1.943e-14 (200 ns), -1.566e-14 (225 ns), -1.625e-14 (250 ns), -2.07e-14 (275 ns).
  - At 250 ns the hole traps are filled to NT.P = 1e19 cm^-3 in the rows y = -0.0092 ... -0.0061 um. Integrated trapped holes are
    4.85e-15 C/um, with free holes of 5e13-2.4e14 cm^-3 in the nitride.
  - The silicon surface hole quasi-Fermi level is displaced by 14.3 eV (p = 1e-244 cm^-3). In the non-FD run, and in the FD run
    at 500 ns and 1 us, it is 0 within 0.06 eV.

  After 300 ns the hole current decays again: trapped holes are 1.2e-16 C/um at 500 ns and 1.6e-16 C/um at 1 us.

  Reading (not proven): the silicon hole density at the inverted surface (about 0.1 cm^-3) is far below the CLIM.DD cut-off, so
  its quasi-Fermi level is not determined by the Newton solve. The DYNASONOS Si<->nitride tunnelling uses that quasi-Fermi level
  for the occupation of the silicon valence band. Once the level drops by several eV, the silicon valence states at the hole-trap
  energy look empty, electrons leave the nitride hole traps, and the hole occupancy and the hole current grow every step.
  The non-FD run never left equilibrium (hole current <= 1.6e-19 A/um).
- **Crash at 1.529 us.** The log is smooth up to the last step (hole current -2.3e-15 A/um, blocking current 2.6e-12 A/um, slowly
  rising). The next step gave "NaN or Inf in SONOS tunnel current". There is no .str after 1 us, so the cause is not identified.

The FD + PF-on + hole-trap combination at 1e-9 s steps is therefore not usable as it stands. The default-step DIAG_FD runs
(SONOS, 10 ns) did not show this, but they were short.

## Summary

1. The electron loss in the 300 K TANOS Program is the time-step error of the DYNASONOS trap update, confirmed at +16 V.
   - dt 1e-9 s converges to 0.25 % (vs 1e-10 s).
   - With fine steps, PF on and PF off differ by only 1.3 % at 2 us.
   - The V4 PF-on saturation is the artifact.
2. A fine-step PF-on Program to 100 us is not feasible (about 1e5 steps).
3. Without emission, the default steps underestimate Q by up to 11 % (65 ns) and by 4.4 % at 1.8 us, with the error shrinking.
4. FD with PF on and hole traps shows a non-physical hole runaway at fine steps and a NaN at 1.53 us.
