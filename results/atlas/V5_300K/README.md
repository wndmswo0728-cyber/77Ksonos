# V5 decks, 300 K, SONOS and TANOS (ATLAS-only, verified)

Decks: atlas/V5/{SONOS,TANOS}/300/<DEV>_300K.in (make_v5.py, D50 steps, FERMIDIRAC in silicon only, no emission in the pulses,
Erase continued from the Program state without LOAD, reads in a second `go atlas` with the stack as insulators). The uploaded .in
files are identical to the repo decks. Both runs finished without errors: SONOS 3.21 h, TANOS 3.42 h (wall time from rto.xml;
read part ~11 min). Logs here (renamed: `<DEV>_{initial,PGM,ERS}_temp_300.log` reads, `<DEV>_TRNS_{PGM,ERS}_temp_300.log` pulses).
Analysis: v5an.py (VT by interpolation of log Id at 1e-9/1e-8/1e-7 A, max-gm VT, charge, hole-current checks).

## Results

| | SONOS V5 | SONOS team original / V3 static read | TANOS V5 | TANOS V4 (1-D, from its saved charge) |
|---|---|---|---|---|
| VT initial (1e-9 A) | 0.2458 V | 0.2455 / 0.2458 V | 0.4961 V | 0.496 V |
| VT PGM (1e-9 A) | 4.6914 V | 3.0679 / 3.0681 V | 7.5491 V | 4.518 V |
| VT ERS (1e-9 A) | 1.3315 V | 1.3146 / 1.3148 V | 0.2973 V | 0.463 V |
| MW (1e-9 A) | **3.360 V** | 1.753 V | **7.252 V** | 4.05 V |
| PGM charge (C/um) | -1.3522e-14 | -8.357e-15 | -4.4863e-14 | -2.229e-14 (PF artifact) |
| ERS charge (C/um) | -3.131e-15 (76.8 % removed) | -3.208e-15 (61.6 %) | +1.234e-15 (102.7 %, over-erased) | +1.88e-16 |
| max gm initial / PGM / ERS (A/V) | 2.443 / 2.445 / 2.444e-5 | 2.445e-5 | 3.545 / 2.754 / 3.545e-5 | |

## Checks

- Read part (second `go atlas`): the initial VT equals the verified V3 static read (0.2458 V) and the V4 TANOS initial read (0.4961 V);
  SONOS max gm equal for all three states (no rigid shift). The read inside the same file works.
- No hole runaway with FD in silicon only: tunnel-oxide hole current <= 1.7e-24 (SONOS) / 2.9e-20 A/um (TANOS) during Program; the
  stored charge rises monotonically during the hold (the only decreases are 0.06 % / 0.14 % back-tunnelling in the 1 us at 0 V after
  the pulse).
- Hold steps 313/314 for 1 ns-100 us (nominal D50: ~225; ATLAS took some smaller steps).
- TANOS PGM read: VT(1e-9 A) 7.55 V lies near the end of the team range (1 -> 8 V); the sweep ends before max gm (2.754e-5 vs 3.545e-5),
  so VT_gm of this state is not valid; the 1e-9 A VT is (crossing inside the sweep). For 77 K the PGM VT may exceed 8 V -> the TANOS PGM
  read range has to be widened (e.g. 1 -> 11 V as TANS).

## Why V5 differs from the team original (SONOS 300 K)

FERMIDIRAC in silicon raises the 300 K injection about 4x at the start (DIAG_FD), so the Program charge is 1.62x larger and VT_PGM
1.62 V higher. Smaller time steps (V4/team steps underestimated the charge by 5-11 %) and no emission in the pulses also contribute.
The Erase charge is nearly the same (-3.13 vs -3.21e-15 C/um).

## Not done yet

- Step check (PD100 vs the D50 Program): no PD100 log in this upload.
- 77 K runs; TANS.
