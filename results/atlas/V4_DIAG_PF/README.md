# TANOS 300 K Program PF diagnostic (ATLAS-only, verified)

Decks: atlas/V4/DIAG_PF/TANOS/300/DIAG_PF_TANOS_300K_{PFon,PFoff}.in (uploaded copies identical to the repo; run 15-18 min each,
no errors). PFon netcharge(t) = V4 TANOS 300 K Program log exactly (deck check passed).

| t | Q PFon (C/um) | Q PFoff | Q V4 77 K |
|---|---|---|---|
| 1 us | -1.716e-14 | -1.876e-14 | -1.381e-14 |
| 10 us | -2.068e-14 | -2.738e-14 | -2.409e-14 |
| 100 us | -2.229e-14 | -3.698e-14 | -3.322e-14 |

1. The 300 K saturation is caused by PF emission: without thermal emission (PFoff) the charge keeps rising to 100 us.
   Trapped holes with PF on: 1.55e-16 C/um at 100 us (0.7 %), negligible. .str integrals = probe (4 digits).
2. With PF on the emitted electrons leave the simulation without a terminal current. At 100 us: S/D current -2.64e-9 A/um
   (= SONOS.CURR tunnelling-insulator electron current 2.64e-9), gate 4.7e-12, blocking-insulator current 7.4e-14,
   storage rate dQ/dt 5.9e-12. Sum of terminal currents -2.63e-9 vs -dQ/dt +5.9e-12: not conserved. PFoff (and V4 SONOS 300 K,
   SONOS 77 K, TANOS 77 K) keep sum of terminal currents ~ -dQ/dt. Physically the emitted electrons would be retrapped (gate-side
   rows still nearly empty: 1.5e18 of 5e19 at 100 us) or leave through the blocking layer as gate current; neither happens.
   Manual: DYNASONOS PF emission = Eq. 3-590 (process D); Section 3.14 (PF.NITRIDE conduction as a generation term) "only applies
   to steady state simulations". The internal sink is not documented.
3. Consequence: the direction (300 K loss, none at 77 K) is physical, the size of the 300 K TANOS loss is not reliable. Range for the
   300 K Program charge with the current injection model: -2.23e-14 (PFon) to -3.70e-14 C/um (no thermal emission).
   PFoff 300 K > V4 77 K reflects the Boltzmann injection deficit at 77 K (results/atlas/V4_DIAG_INJ).
4. SONOS.CURR tunnelling-insulator current in TANOS exceeds the storage rate also with PF off (x1.7 at 100 us, 13 % from 10 ns) while
   the terminal currents balance; its meaning for TANOS is unclear (SONOS 0-10 ns matched exactly).
Scripts: diag_pf.py, int_pf.py (need ../V4_DIAG_INJ/strlib.py).
