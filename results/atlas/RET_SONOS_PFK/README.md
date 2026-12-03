# SONOS retention with PF kept and the ATLAS emission floor lowered (PFK), ATLAS-only, checked 2026-12-03

Decks: `atlas/RET/SONOS/{300,77}/SONOS_RET_PFK_<T>K.in` (uploaded decks = repo decks, `diff` empty) = SONOS_RET_P160_<T>K.in with only
`pf.b=1e3 pf.a=1e-5 pf.barrier=Enit - kT ln 1e10` on the part-1 NITRIDECHARGE line (300 K 0.6047357 eV, 77 K 1.0472155 eV) and
`sonos.rates` on the RETEN output. Eq. 3-590 / 3-757 unchanged; floor PF.B x 1e-16 = 1e-13 /s (P160: 1e-3 /s).
Run time ~42 min each (.str stamps 21:10 -> 21:42 / 21:40, reads to 21:51 / 21:50). Logs here (renamed): SONOS_RET_PFK_<kind>_<T>K.log.
Scripts (python3 -I <script> <folder with P160_300, P160_77, PFK_300, PFK_77>): qt.py, reads.py, balance.py; rows.py also needs the
folder of ../RET_SONOS_FLOORTEST/strlib.py as 2nd argument.

## 1. Results (VT at 1e-9 A, 2nd-go static reads)
| | VT init | VT PGM | VT 3e8 s | dVT kept | Q/Q0 3e8 s |
|---|---|---|---|---|---|
| 300 K PFK | 0.2450 | 3.1906 | 1.1277 | 30.0 % | 0.349 |
| 77 K PFK | 0.6523 | 3.5963 | 2.4251 | 60.2 % | 0.647 |
| 300 K P160 | 0.2450 | 3.1906 | 0.9314 | 23.3 % | 0.271 |
| 77 K P160 | 0.6523 | 3.5963 | 1.6629 | 34.3 % | 0.417 |

Reads valid: initial and PGM reads identical to P160 (PF parameters act only in the retention); max gm equal for all states at one T
(300 K 2.448-2.453e-5, 77 K 1.925-1.926e-4); netcharge in the read = end of the transient; SS 91.8 (300 K), 22.0-23.8 mV/dec (77 K, 0.1 V grid).

Q(t)/Q0 (qt.py): equal to P160 and to FLOORTEST noPF up to 1 s (0.92076 / 0.92077 = tunnel-side row back-tunnelling), PFK above P160
from ~100 s. 77 K PFK: 0.759 at 1e4-1e6 s (flat), then 0.751 (1e7), 0.700 (1e8), 0.647 (3e8). 300 K PFK: 0.750 (1e4), 0.591 (1e6),
0.405 (1e7), 0.349 (3e8).

## 2. Emission now follows the PF formula (rows.py, RETEN .str with sonos.rates, x = 1.5 um)
Implied emission e = (k sigma v_th n (Nt-nt) - 832)/nt with k = 13.59 (FLOORTEST fit) vs Eq. 3-590 (PF.B 1e13, 1.2 eV, eps 7.5):
- 300 K: 5.03e-5 / 2.42e-5 / 8.31e-6 / 3.10e-6 / 1.08e-6 / 7.11e-7 /s vs formula 5.0e-5 / 2.4e-5 / 8.3e-6 / 3.1e-6 / 1.1e-6 / 7.0e-7
  (fields 0.38-0.05 MV/cm): equal within ~1 % in every row.
- 77 K: 1.00e-13 /s (the new floor) in every filled row; formula 1e-50..1e-65 /s -> no emission. Nitride free electrons ~1e-8 cm^-3
  (P160 1e2-1e3).
So PF is in the retention at both temperatures with its own temperature dependence; the 1e-3 /s floor of the P160 runs is gone.

## 3. Where the charge is at 3e8 s
- 77 K PFK: no blocking-side pile-up (edge row 1.4e14 cm^-3; P160 3.3e19, 81 % of the charge). Rows y -0.01069..-0.00824 keep 1e19,
  row -0.00711 3.5e18, the two tunnel-side rows are empty: loss = tunnelling out from the tunnel side, moving inward with time.
- 300 K PFK: edge row 1.19e19 (35.8 % of the charge; P160 52 %), interior rows 2.1-4.1e18, tunnel-side rows empty: PF-emitted electrons
  drift toward the blocking side and are recaptured there (blocking-oxide electron charge per decade <= 1e-32 C/um), the rest leave through the tunnel oxide.

## 4. Charge balance (balance.py: dQ per decade vs time integral of the logged tunnel-oxide electron current 2279)
- 77 K PFK: ratio 1.00-1.08 in every decade from 1e-6 to 3e8 s (1.28 in 1e4-1e5 s where dQ is only 2e-18 C/um). The P160 late-time
  excess (logged current 55-8200x the charge loss after 1e5 s, at both T) is absent -> it came from the floor-generated nitride free electrons.
- 300 K PFK: ratio ~1.0 up to 1e4 s; after that 0.26 / 0.58 / 1.85 / 74 / 114 per decade (1e4 s -> 3e8 s). Same kind of mismatch as P160,
  now with real PF free electrons (n 0.004-10 cm^-3). Cause not identified; Q(t) and VT come from the solved state (row emission = Eq. 3-590),
  but the logged current cannot confirm the 300 K loss after 1e4 s.

## Consequence
With PF kept and the floor removed, the 77 K / 300 K difference in these runs comes from the PF temperature dependence (300 K emission
7e-7..5e-5 /s at the retention fields, 77 K none) on top of a nearly temperature-independent tunnel loss (both T 0.92 at 1 s).
77 K keeps 60.2 % of dVT after 3e8 s vs 30.0 % at 300 K (SONOS, ATLAS-only).
