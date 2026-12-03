# TANOS 300 K retention time-step test (DTT), ATLAS-only, checked 2026-12-03

Deck: `atlas/RET/TANOS/300/DTTEST/TANOS_RET_DTT_300K.in` (uploaded deck = repo deck, `diff` empty), from
`atlas/RET/make_ret_dttest.py`. Same as `TANOS_RET_PFK_300K.in` except the retention steps: dt.max 10 s to 3e3 s, 30 s to 3e4 s
(PFK: dt.max 1e7 s, ATLAS grew dt to ~0.17 t), end 3e4 s, .str at 1e4 s and 3e4 s with sonos.rates, no reads.
Run time: 2.6 h in total (13:03 -> 15:39), 1290 retention steps, 6.5 s per step (1e4 -> 3e4 s: 667 steps in 72.6 min).
Files here: `TANOS_RET_DTT_TRNS_Retention_300K.log` (renamed), `dtt.py`. The .str files are in the user's upload (300_test.zip).

```
python3 -I dtt.py TANOS_RET_DTT_TRNS_Retention_300K.log ../RET_TANOS_TANS_PFK/TANOS_RET_PFK_TRNS_Retention_300K.log \
    ../RET_TANOS_TANS_PFK/TANOS_RET_PFK_TRNS_Retention_77K.log [<folder with the DTT .str> ../RET_SONOS_FLOORTEST]
```

## 1. Same start
DTT and PFK 300 K are identical row by row (time and netcharge) up to 55.7 s (89 rows), where dt reaches the 10 s limit.

## 2. Q/Q0 (Q0 = PGM read netcharge -9.909049e-15 C/um)
| t (s) | 1 | 1e2 | 1e3 | 3e3 | 1e4 | 2e4 | 3e4 | 1e5 | 1e6 | 3e8 |
|---|---|---|---|---|---|---|---|---|---|---|
| DTT 300 K (dt.max 10/30 s) | 0.9208 | 0.9092 | 0.8420 | 0.7869 | 0.7578 | 0.7549 | 0.7535 | - | - | - |
| PFK 300 K (ATLAS steps) | 0.9208 | 0.9092 | 0.8409 | 0.7824 | 0.7411 | 0.7252 | 0.7141 | 0.6709 | 0.5088 | 0.4002 |
| PFK 77 K | 0.9209 | 0.9106 | 0.8490 | 0.7944 | 0.7616 | 0.7590 | 0.7589 | 0.7589 | 0.7585 | 0.6803 |

- With smaller steps the 300 K run loses less: +0.017 Q0 at 1e4 s, +0.039 Q0 at 3e4 s. The large PFK steps add charge loss.
- With small steps 300 K stays close to 77 K up to 3e4 s (0.7535 vs 0.7589). PFK showed a 0.045 gap at 3e4 s; about 0.039 of it
  (~88 %) was the step error.

## 3. Charge balance (end-of-step tunnel current 2279 x dt vs dQ)
| window (s) | DTT dt | DTT ratio | PFK dt | PFK ratio |
|---|---|---|---|---|
| 1e2-3e2 | 10 | 0.993 | 31 | 0.978 |
| 3e2-1e3 | 10 | 0.993 | 91 | 0.946 |
| 1e3-2e3 | 10 | 0.993 | 227 | 0.899 |
| 2e3-3e3 | 10 | 0.991 | 392 | 0.847 |
| 3e3-5e3 | 30 | 0.973 | 615 | 0.767 |
| 5e3-1e4 | 30 | 0.935 | 1170 | 0.535 |
| 1e4-1.5e4 | 30 | 0.769 | 2021 | 0.215 |
| 1.5e4-2e4 | 30 | 0.638 | 2911 | 0.103 |
| 2e4-2.5e4 | 30 | 0.644 | 3810 | 0.083 |
| 2.5e4-3e4 | 30 | 0.677 | 4572 | 0.085 |

(0.993 instead of 1 at dt 10 s is the end-of-step quadrature; the trapezoid gives 0.997.) Smaller steps move the balance toward 1 in every
window. After 1e4 s it stays at 0.64-0.77 with dt 30 s, while the charge loss itself becomes small (dQ per 5000 s 2e-17 -> 7e-18 C/um).
The unexplained part is in the same direction as the PFK error (more charge loss than the tunnel current). Whether 10 s or smaller steps
remove it was not tested.

## 4. .str with sonos.rates (x = 1.5 um)
- 1e4 s: ATLAS's own trap rates (830 + 832, integrated over the nitride) give 0.83 of the actual last-step charge change (PFK 3e8 s .str: 138x).
  3e4 s: 0.63. Same picture as the log balance.
- The blocking-side rows have the largest PF emission (e_PF 9.6e-4 /s at 1e4 s, 5.4e-4 /s at 3e4 s; e_PF x 30 s = 0.029 / 0.016). The blocking
  edge row fills (1.00e19 -> 1.63e19 from 1e4 to 3e4 s), the second row empties (5.8e18 -> 3.9e18), the two tunnel-side rows are almost
  empty (8e16 -> 1.1e16, 5e10). The tunnel-side interior row (y -0.00711) still holds 1.0e19 at e_PF ~2e-6 /s (emission time ~5e5 s).

## Consequence
- Cause confirmed: the 300 K PFK retention after ~1e3 s depends on the time step. ATLAS's default growth (dt ~0.17 t) overestimates the
  300 K charge loss (by 0.039 Q0 already at 3e4 s). The same balance pattern appears in SONOS and TANS PFK 300 K and in the team runs
  (same METHOD), so their 300 K values after ~1e3 s are affected too (only TANOS was tested). All 300 K 3e8 s ATLAS values
  (Q/Q0 and VT, e.g. TANOS 0.400 / 0.967 V) are not usable. 77 K is not affected (e x dt <= 1e-6, balance 0.96-1.13).
- A 3e8 s run with steps of this size is not possible: the blocking-side row keeps e_PF ~5e-4 /s, so dt must stay at <= 30 s (and 30 s
  still leaves the 0.64-0.77 balance), i.e. >= 1e7 steps x 6.5 s = >= 2 years.
- Up to 3e4 s ATLAS shows almost no temperature difference (0.7535 vs 0.7589). A possible 300 K-only loss later (PF emission from the
  interior rows at ~2e-6..7e-6 /s acts on 1e5-1e6 s) cannot be calculated with ATLAS in practical time.
