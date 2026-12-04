# TANOS 300 K retention with first-order time integration (BDFTEST), ATLAS-only, checked 2026-12-04

Decks: `atlas/RET/TANOS/300/BDFTEST/TANOS_RET_BDF{20,80}_300K.in` (uploaded decks = repo decks, `diff` empty), from `atlas/RET/make_ret_bdf.py`
= TANOS_RET_PFK_300K.in + retention METHOD `^2ndorder ^tauto` and fixed log steps (20 / 80 per decade) to 3e8 s.
Both runs finished without errors (run output warnings: 66 x "Projection cannot be done" (= the 66 NIT.N solves), electrode/metal-region notes). Run time: BDF20 44 min (retention 31 min,
310 steps), BDF80 2.0 h (retention 108 min, 1189 steps); ~5.5-6 s per step, about the same as TR-BDF2 (6.5 s).
The time column shows the fixed steps as written (plus 18 / 21 extra zero-length rows at segment ends).
Files here: `TANOS_RET_BDF{20,80}_TRNS_Retention_300K.log` (renamed), `bdf.py`, `rows_bdf.py` (.str in the user's upload 300_test2.zip).

```
python3 -I bdf.py . ../RET_TANOS_DTT/TANOS_RET_DTT_TRNS_Retention_300K.log ../RET_TANOS_TANS_PFK
python3 -I rows_bdf.py ../RET_SONOS_FLOORTEST <BDF upload folder> <DTT upload folder>
```

## 1. Q/Q0 (Q0 = PGM read netcharge -9.909049e-15 C/um)
| t (s) | 1e-3 | 1 | 1e2 | 1e3 | 3e3 | 1e4 | 3e4 | 1e5 | 1e6 | 1e7 | 1e8 | 3e8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BDF20 | 0.9964 | 0.9209 | 0.9139 | 0.8660 | 0.8107 | 0.7546 | 0.7261 | 0.6888 | 0.5671 | 0.4082 | 0.4147 | 0.4094 |
| BDF80 | 0.9964 | 0.9209 | 0.9139 | 0.8664 | 0.8123 | 0.7614 | 0.7432 | 0.7177 | 0.6244 | 0.5197 | 0.4844 | 0.4639 |
| DTT (TR-BDF2, dt <= 10/30 s) | 0.9940 | 0.9208 | 0.9092 | 0.8420 | 0.7869 | 0.7578 | 0.7535 | - | - | - | - | - |
| PFK 300 K (TR-BDF2, ATLAS steps) | 0.9940 | 0.9208 | 0.9092 | 0.8409 | 0.7824 | 0.7411 | 0.7141 | 0.6709 | 0.5088 | 0.4326 | 0.4198 | 0.4002 |
| PFK 77 K | 0.9945 | 0.9209 | 0.9106 | 0.8490 | 0.7944 | 0.7616 | 0.7589 | 0.7589 | 0.7585 | 0.7548 | 0.7239 | 0.6803 |

## 2. Findings
1. Still step-dependent after ~1e3 s: BDF20 and BDF80 differ by 0.017 at 3e4 s, 0.057 at 1e6 s, 0.055 at 3e8 s. At 3e4 s the
   ordering by step size is the same as with TR-BDF2: DTT (dt 30 s) 0.7535 > BDF80 (dt ~600 s) 0.7432 > BDF20 (~2500 s) 0.7261 >
   PFK (~4600 s) 0.7141. Larger steps -> more loss, so the first-order scheme does not remove the step error.
   BDF20 also gains charge between 1e7 and 1e8 s (0.4082 -> 0.4147) at 0 V.
2. Different result where both schemes are step-converged: before ~1e3 s BDF20 = BDF80 (within 4e-4) and DTT = PFK (identical to 55 s,
   0.0011 apart at 1e3 s), but the two schemes disagree: BDF loses the tunnel-side edge row slower (Q 1e-3 s 0.9964 vs 0.9940; same 0.9209
   at 1 s) and loses less between 1 s and 1e3 s (0.8660 vs 0.8420).
3. No tunnelling output in first-order mode: logged tunnel-oxide electron current (2279) ~1e-30..1e-32 A/um at all times (DTT 1e-14..1e-21,
   equal to the charge loss); in the .str the trap-to-channel tunnelling rate (830) is exactly 0 in the five interior nitride rows (DTT:
   -3.6e13 cm^-3/s in the second tunnel-side row at 1e4 s, which empties it). The second tunnel-side row keeps 4.9-5.6e17 at 1e4 s (DTT 8.1e16).
   The charge still falls (dQ/dt 2.6-3.6e-20 A/um at 1e4 s) with no rate or current in the outputs that accounts for it, so the
   balance cannot be checked.

## Consequence
The first-order mode (`^2ndorder`) is not usable: it does not reproduce the converged TR-BDF2 result where both are converged, it reports no
DYNASONOS tunnelling in the interior rows, and it keeps the step error. The manual does not describe how DYNASONOS is integrated in this
mode. No other ATLAS time-integration option for DYNASONOS was found in the manual (QUASI tested before: no effect). The 300 K retention after
~3e4 s cannot be computed in ATLAS in practical time (TR-BDF2 needs dt <= ~30 s, >= 1e7 steps). Valid ATLAS 300 K data: DTT to 3e4 s.
