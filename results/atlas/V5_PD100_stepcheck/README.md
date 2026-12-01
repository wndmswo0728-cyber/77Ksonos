# V5 step check: D100 vs D50 Program (ATLAS-only, verified)

Logs (renamed uploads, 2026-12-01): SONOS_D100_300.log, TANOS_D100_300.log (V5 PD100 decks, FD in silicon only), SONOS_D100_77.log
(the OLD PD100 deck with FD on every region). All three were generated before the tau fix: tau.n/tau.p were still on the NITRIDECHARGE
line. Compared with the D50 Program of the same deck version: results/atlas/V5_300K/<DEV>_TRNS_PGM_temp_300.log (300 K) and
results/atlas/V5_SONOS_PD_allFD/TRNS_PGM_D50_SONOS_allFD_temp_77.log (77 K). Script: pd100.py.

| case | D100 reached | Q(100 us) D100 | Q(100 us) D50 | D50/D100 | largest deviation during the pulse | D50 error estimate (2 x difference) |
|---|---|---|---|---|---|---|
| SONOS 300 K | 100 us (534 rows) | -1.35812e-14 | -1.35299e-14 | 0.9962 | 0.61 % at 30 us | ~0.8 % |
| TANOS 300 K | 100 us (534 rows) | -4.50124e-14 | -4.49258e-14 | 0.9981 | 0.67 % at 30 ns | ~0.4 % |
| SONOS 77 K (old, FD everywhere) | 2.22 us (1719 rows), stopped | - | -1.44197e-14 | 1.0061 at 2 us | - | not available |

- 300 K: D50 passes the 1 % criterion at 100 us. Electron balance (stored / injected, step-end rule) D100 0.982 / 0.964 vs D50 0.971 /
  0.952 (SONOS / TANOS); the TANOS netcharge also contains trapped holes (2.8 % of Q in the D50 .str) that had no hole current.
- These are tau-bug versions on both sides. The step error comes mainly from capture (up to ~1e7 /s); TAU emission (1e4 /s) is much
  slower, so the D50 error should be similar after the fix. Not checked.
- Old 77 K D100: from 0.58 us a tunnel-oxide hole current appears (1e-69 -> 1e-22 A/um) and from ~1 us the time step stays near 1e-9 s
  (allowed 1e-7 s), substrate current 5e-13 -> 3e-10 A/um: 1346 steps for 1 -> 2.2 us. Same family of problems as FD on every region
  at 300 K (V5_SONOS_PD_allFD). The current V5 decks have FD only in silicon; whether the 77 K full run shows the same slowdown is not
  known (check its TRNS_PGM log: step size and hole current).
