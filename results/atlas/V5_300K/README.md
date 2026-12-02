# V5 decks, 300 K, SONOS and TANOS (ATLAS-only) - SUPERSEDED by results/atlas/V5_run2 (tau removed)

**DECK BUG (found 2026-12-01, my error): these runs still had `tau.n=1.0e-4 tau.p=1.0e-4` on the part-1 NITRIDECHARGE line.**
make_v5.py inserted the FD MODELS lines before editing the NITRIDECHARGE line by its old index, so it edited the CONTACT line
and left tau in every V5 deck (full, PD50, PD100; the comment above the line said "removed"). With `^pf.nitride` in the pulses
the TAU emission (1e4 /s, both carriers, any T) was therefore active in Program and Erase, against the agreed setting (no
emission in the pulses). The Program/Erase values below are NOT the intended V5 result; the reads (part 2) are valid reads of
these states. Fixed in make_v5.py (decks regenerated, only the part-1 NITRIDECHARGE line changed); rerun needed.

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

## Trend check (2026-12-01; v5chk scripts in the session scratchpad, numbers below)

| data | check | result |
|---|---|---|
| Id-Vg | state curves = rigid shifts of the initial curve (Vg difference at 1e-12..1e-6 A) | SONOS PGM 4.442-4.449 V, ERS 1.085-1.088 V; TANOS PGM 7.053-7.055, ERS -0.199 V (spread <= 7 mV); SS (91-92 SONOS, ~83 mV/dec TANOS) and max gm equal; SONOS initial = team curve to 1 mV |
| Id-Vg vs charge | 1-D dVT from the saved nt/pt profiles vs read dVT | SONOS 4.448/1.087 vs 4.446/1.086 V, TANOS 7.056/-0.199 vs 7.053/-0.199 V |
| netcharge (pulse) | monotonic, = q(int pt - int nt) of the .str | no wrong-way steps during the pulses; .str integrals = log to 4 digits |
| electron balance | change of trapped electrons vs integral of the tunnel electron current (2279) | Program stored/injected 0.970 (SONOS) / 0.951 (TANOS), worst in 10-100 us (0.954 / 0.886, dt 2e-6 s): step loss; Erase electrons removed = tunnel-out within 3-4 % |
| trapped holes | hole current (2281/2282) vs trapped-hole change | holes appear with NO hole current: SONOS PGM 587 /um, ERS 14967 /um (+2.30e-15 C/um during Erase = 22 % of the Erase charge change); TANOS PGM 7930 /um, ERS 9402 /um. 1-D VT effect of the holes: SONOS ERS -0.72 V, TANOS PGM -0.25 V, ERS -0.23 V. V4 (PF on, so tau unused): SONOS ERS 225 /um. Probable cause: the tau.p term (not proven) |
| trapped e profile | PGM: tunnel-side rows full, decay toward the gate; ERS: tunnel-side rows emptied | SONOS PGM 4.5e19 in the 5 tunnel-side rows, 2.9e12 at the gate side; ERS 2.2e17 at the tunnel row, 2.5e19 at -3.9 nm. TANOS PGM 4.6-4.8e19 in 13 of 15 rows. Uniform along x except the first gate-edge node column |
| band diagram (0 V, x = 1.5 um) | Gauss law across the nitride with the .str potential | eps*(E_tun - E_blk) = nitride sheet charge to 4 digits; PGM: Si surface accumulated (SONOS p_s 3.9e19), nitride Ec up 1.2-1.5 eV; ERS SONOS flat-band; TANOS ERS depleted (net + charge) |
| current density | .str saved at 0 V after the pulse | only small residual currents (max |J| 3.8e-2 SONOS / 0.33 A/cm2 TANOS, hole current at the accumulated Si surface near a gate edge; back-tunnelling 4e-5 / 2.5e-3 A/cm2). The Program/Erase current density is not in these .str: the team decks saved PGM/ERS at +16 V / -12 V (end of the pulse), V3-V5 save at 0 V after the fall edge |
