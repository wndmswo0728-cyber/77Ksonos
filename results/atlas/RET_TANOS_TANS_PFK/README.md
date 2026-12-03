# TANOS and TANS retention with PF kept and the ATLAS emission floor lowered (PFK), ATLAS-only, checked 2026-12-03

Decks: `atlas/RET/{TANOS,TANS}/{300,77}/<DEV>_RET_PFK_<T>K.in` (uploaded decks = repo decks, `diff` empty), built by
`atlas/RET/make_ret_pfk.py` from the team TANOS/TANS retention decks with the same changes as SONOS PFK (MODELS before CONTACT,
reads in a 2nd `go atlas` with the stack as insulators, NIT.N 66 steps to 1e19, Nnit 5e19, simflags -160, PF kept with
pf.b 1e3 / pf.a 1e-5 / pf.barrier Enit - kT ln 1e10 -> Eq. 3-590 unchanged, floor 1e-13 /s). Retention starts from the NIT.N state
(team method), not from a Program pulse. Run times (file stamps): TANOS ~40 / ~44 min, TANS ~60 / ~68 min (300 / 77 K).
Logs here (renamed): `<DEV>_RET_PFK_<kind>_<T>K.log`. Scripts need the run outputs in `<folder>/<DEV>/<T>/` (as uploaded; qt.py and
reads.py also SONOS/300, SONOS/77 with the SONOS PFK outputs):
`python3 -I qt.py <folder> <results/atlas>`, `reads.py <folder>`, `balance.py <folder> [DEV]`, `rows.py <folder> ../RET_SONOS_FLOORTEST [DEV]`.

## 1. Results (VT at 1e-9 A, 2nd-go static reads; SONOS PFK from ../RET_SONOS_PFK for comparison)
| | VT init | VT PGM | VT 3e8 s | dVT kept | Q/Q0 3e8 s |
|---|---|---|---|---|---|
| SONOS 300 K | 0.2450 | 3.1906 | 1.1277 | 30.0 % | 0.349 |
| SONOS 77 K | 0.6523 | 3.5963 | 2.4251 | 60.2 % | 0.647 |
| TANOS 300 K | 0.4955 | 2.0739 | 0.9670 | 29.9 % | 0.400 |
| TANOS 77 K | 0.8490 | 2.4293 | 1.8070 | 60.6 % | 0.680 |
| TANS 300 K | 0.4098 | 1.9882 | 0.6260 | 13.7 % | 0.169 |
| TANS 77 K | 0.7411 | 2.3202 | 1.2462 | 32.0 % | 0.404 |

Q0 = netcharge of the PGM read (-9.909049e-15 C/um in all six runs). dVT_PGM 1.578-1.580 V for TANOS and TANS (Al2O3 blocking,
eps 9.3) vs 2.945 V for SONOS (SiO2 blocking), same trapped charge.
Reads valid: max gm equal for the three states at one T within 0.2 % (TANOS 3.552-3.557e-5 / 2.791-2.796e-4, TANS 4.409-4.415e-5 /
3.464-3.470e-4 A/V at 300 / 77 K); netcharge in each read = end of the transient; SS (1e-11..1e-9 A) TANOS 82 / 20.8-21.9, TANS
77.8 / 20.1-20.9 mV/dec; the PGM read range 1 -> 6 V contains the 1e-11 and 1e-9 A crossings.

Q(t)/Q0 (qt.py):
- TANOS: like SONOS. 0.921 at 1 s at both T (tunnel-side row back-tunnelling), 77 K 0.76 flat from 1e4 to 1e6 s, then 0.724 (1e8),
  0.680 (3e8). 300 K 0.741 (1e4), 0.509 (1e6), 0.400 (3e8).
- TANS (1 nm tunnel oxide): ~10 % lost before the first logged step (1 us), 0.693 / 0.700 at 1 s, 0.582 at 1e3 s at both T
  (temperature-independent tunnelling). After 1e4 s 300 K falls to 0.341 (1e6), 0.169 (3e8); 77 K 0.497 (1e6), 0.405 (1e7) and flat
  to 3e8 s (0.404).

## 2. Emission follows the PF formula (rows.py, RETEN .str with sonos.rates, x = 1.5 um)
Implied emission e = (k sigma v_th n (Nt-nt) - 832)/nt, k = 13.59 (FLOORTEST fit), vs Eq. 3-590 (PF.B 1e13, 1.2 eV, eps 7.5):
- TANOS 300 K: 6.61e-5 / 3.03e-5 / 9.89e-6 / 3.56e-6 / 1.20e-6 / 7.80e-7 /s vs formula 6.6e-5 / 3.0e-5 / 9.9e-6 / 3.6e-6 / 1.2e-6 / 7.7e-7.
- TANS 300 K: 2.30e-5 / 1.22e-5 / 5.15e-6 / 3.21e-6 /s vs 2.3e-5 / 1.2e-5 / 5.1e-6 / 3.2e-6. Equal within ~1 % in every filled row.
- 77 K (both): 1.00e-13 /s (the new floor) in every filled row; formula 1e-48..1e-62 /s -> no emission. Nitride free electrons ~1e-8 cm^-3.

## 3. Where the charge is at 3e8 s (nitride rows y -0.0120 (blocking side) .. -0.0050 (tunnel side); PGM: 1e19 in the rows, blocking
edge row empty, tunnel edge row 8.1 % of the charge, -160 rounding as in SONOS P160)
- TANOS 77 K: rows -0.01069..-0.00824 keep 1e19, row -0.00711 5.5e18, the two tunnel-side rows empty; blocking edge row 1.4e14 (no pile-up).
- TANS 77 K: rows -0.01069 and -0.00944 keep 1e19, the four tunnel-side rows empty (1 nm oxide reaches deeper); edge row 1.35e14.
  The remaining rows are beyond the tunnelling reach and PF does not emit at 77 K -> Q flat from 1e7 s.
- TANOS 300 K: blocking edge row 1.41e19 (37.8 % of the charge), interior 2.3-4.5e18, two tunnel-side rows empty.
- TANS 300 K: blocking edge row 7.4e18 (40.1 %), interior 0.7-3.1e18, three tunnel-side rows empty.
  At 300 K PF-emitted electrons are recaptured at the blocking side (as SONOS PFK 300 K); the rest leaves through the tunnel oxide
  (blocking-oxide electron charge per decade <= 1e-34 C/um).

## 4. Charge balance (balance.py: dQ per decade vs time integral of the logged tunnel-oxide electron current 2279)
- 77 K: |ratio| 0.96-1.13 in every decade from 1e-6 to 3e8 s (TANOS 1.25 in 1e4-1e5 s where dQ is 1.8e-17; TANS 1.20 in 1e7-1e8 s,
  dQ 1.3e-17 C/um).
- 300 K: 0.96-1.15 up to 1e3 s; after that TANOS 0.89 / 0.13 / 0.63 / 3.3 / 134 / 189, TANS 0.42 / 0.55 / 0.91 / 2.5 / 15 / 32 per decade
  (1e3 s -> 3e8 s). Same pattern as SONOS PFK 300 K (0.97 / 0.26 / 0.58 / 1.85 / 74 / 114). Cause not identified; Q(t) and VT come from
  the solved state (row emission = Eq. 3-590), but the logged current cannot confirm the 300 K loss after 1e4 s in any of the three.
- The sum of the terminal currents (20-23) is 1.3-2.6 x dQ in every decade after 1 ms at both T (also where 2279 = dQ exactly), so it is not a
  usable balance either.

## 5. Team runs (no PFK) for reference only (not a one-change comparison: 64-bit, PF floor 1e-3 /s, team MODELS order, NIT.N steps)
Q/Q0 3e8 s 300 / 77 K (team: Q0 = first logged row): SONOS 0.279 / 0.426, TANOS 0.326 / 0.510, TANS 0.179 / 0.421.
PFK: SONOS 0.349 / 0.647, TANOS 0.400 / 0.680, TANS 0.169 / 0.404 (TANS with Q0 = first row: 0.187 / 0.446).

## Consequence
With PF kept at its own temperature dependence (300 K emission 7e-7..7e-5 /s at the retention fields, 77 K none) all three stacks keep
more of the window at 77 K after 3e8 s: dVT kept SONOS 60.2 vs 30.0 %, TANOS 60.6 vs 29.9 %, TANS 32.0 vs 13.7 % (77 vs 300 K,
ATLAS-only). The tunnelling part (first 1e3 s) is nearly the same at both T (Q/Q0 differs by <= 0.008 at 1e3 s); TANS loses 42 % in it (1 nm oxide), SONOS/TANOS 18 / 16 %.
Open: 300 K logged tunnel current vs dQ after 1e4 s (all three devices).

## 6. Cause of the 300 K mismatch: time step vs trap exchange time (reading from the existing files, not confirmed by a run)
- rates.py: in the 3e8 s .str the nitride-integrated trap rates (830 tunnelling + 832 trap<->CB, ATLAS's own rates) give a charge loss
  rate 138x (TANOS), 52x (SONOS), 69x (TANS) the actual change of the last step at 300 K; the logged tunnel current = integral of 830
  (TANOS -1.746e-22 vs -1.654e-22 A/um). At 77 K rates = actual change (1.02x). So the logged current follows the rates; the stored
  trap charge does not change as the rates say over the large late steps.
- steps.py: the 300 K ratio (logged current x dt / dQ) moves away from 1 as e*dt grows (TANOS 0.99 / 0.96 / 0.88 / 0.66 / 0.13 / 0.13 /
  0.63 / 2.7 / 170 for e*dt 3e-4 ... 500; ATLAS steps dt ~0.17 t, e ~5e-5 /s, up to ~3e-3 /s at the PGM fields of ~1 MV/cm). At 77 K
  e*dt <= 1e-6 throughout and the balance holds.
- Same symptom as DIAG_PF6 (Program): the DYNASONOS trap update is not conserving once (capture + emission) x dt reaches ~0.01-0.1.
- Consequence: 300 K Q(t) and VT after ~1e3-1e4 s are affected by the step size (direction not known), not only "unconfirmed".
  The 77 K results are not affected. Confirmation test (not made): 300 K TANOS retention to 3e4 s with dt.max 30 s (~1000 steps, ~2.3 h
  at the measured 8.3 s/step), compare Q(3e4 s) and the balance with this run. A full 3e8 s run with e*dt << 1 would need >= 1e5 steps.
