# PF emission conservation at +12 V and at 0 V, TANOS 300 K (ATLAS-only, verified)

Decks: atlas/V4/DIAG_PF2/TANOS/300/DIAG_{HF,RET}_TANOS_300K_{PFon,noEmit}.in (uploaded copies identical; 15-36 min, no errors).
Start = V4 TANOS 300 K Program state (Q -2.229e-14 C/um).

## HF: gate +12 V, hold 10 ms
| | Q(10 ms) | integral of channel->nitride current | integral of blocking current | stored change | vanished |
|---|---|---|---|---|---|
| noEmit | -3.814e-14 | 1.635e-14 | 1e-22 | -1.585e-14 | ~0 (3 %) |
| PFon | -2.092e-14 | 1.487e-13 | 7.9e-18 | +0.14e-14 (lost) | 1.50e-13 (all injected electrons + 1.4e-15) |
- PFon at 10 ms: sum of terminal currents -1.4e-11 A/um vs -dQ/dt +6.6e-13: a steady supply that goes nowhere (same signature as V4_DIAG_PF).
- 1 ms .str (x = 1.5 um): in the nitride interior PF emission DOES feed the conduction band (SONOS.RATES 832 < 0 where the electron
  current Jn_y grows, 1.48e-3 -> 1.74e-3 A/cm2). The flow reaching the top nitride row (blocking interface) is 1.18e-3 A/cm2; it is
  captured there (832 = 1.9e23 cm^-3/s) but the row does not fill (nt 9.8e18 of 5e19) and nothing enters Al2O3 (Jn 5e-31) or the gate.
  With PF off (V4_DIAG_PF PFoff) the electrons reaching the top row accumulate there (conserved).
  -> The sink is at the blocking-interface row with PF on: electrons trapped there are removed without any current.
## RET: 0 V, hold 1e4 s
| | Q(1e4 s) | loss | integral of tunnel current (to the channel) |
|---|---|---|---|
| noEmit | -1.18155e-14 | 1.047e-14 (47 %) | -1.082e-14 |
| PFon | -1.05999e-14 | 1.169e-14 (52 %) | -1.214e-14 |
- Extra loss with PF (1.22e-15) = extra tunnel current to the channel (1.32e-15) within the integration error: at 0 V PF is conserving
  (emitted electrons leave through the tunnel oxide, manual process D+E). Thermal part by 1e4 s: 5 % of the initial charge;
  back-tunnelling (T-independent): 47 %.
