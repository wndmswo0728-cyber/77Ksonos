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
