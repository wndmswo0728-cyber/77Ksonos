# V4 runs, SONOS and TANOS (ATLAS-only, 2026-11-29)

Runs (rto.xml): all four finished, no "Cannot trap"/errors. SONOS 300 K 1.59 h, SONOS 77 K 2.77 h, TANOS 300 K 1.83 h,
TANOS 77 K 3.08 h. Decks identical to the repo atlas/V4 decks. Logs in V4_<DEV>_<T>K/ (TRNS logs renamed by the user
with a <DEV>_ prefix).

## Program/Erase states: verified
V4 SONOS 300 K ERS .str = V3 SONOS 300 K ERS .str (all fields within ~1e-6 relative); initial .str identical. Read logs show
the same netcharge as V3 (PGM -8.35645e-15 / ERS -3.20810e-15 at 300 K, -4.97106e-15 / -3.15475e-15 at 77 K).

## V4 in-run reads: WRONG for charged states (rigid shift)
| | V4 read VT 1e-9 A | verified read (V3 static) | shift (same at 1e-13..1e-5 A) |
|---|---|---|---|
| SONOS 300 K initial / PGM / ERS | 0.2458 / 3.4685 / 1.3165 | 0.2458 / 3.0681 / 1.3148 | 0 / +400.4 / +1.8 mV |
| SONOS 77 K initial / PGM / ERS | 0.6557 / 2.4588 / 1.6691 | 0.6557 / 2.2745 / 1.6588 | 0 / +184.4 / +10.4 mV |
Max gm and netcharge are the same; only the curves move. Team original 300 K PGM VT 3.0679 V, so the V3 static read is right.

Cause (quantitative): the trapped charge of the two nitride interface rows (tunnel side and blocking side, N.I double
points) acts twice. Extra sheet = row value x half cell (0.145 nm), dVT = Q/eps0 x distance term:
predicted 1.8 / 383.7 / 10.8 / 176.4 mV vs observed 1.8 / 400.4 / 10.4 / 184.4 mV (300 K ERS, 300 K PGM, 77 K ERS, 77 K PGM).
Condition: the run starts with the stack as semiconductors and the state is LOADed after the stack was already switched
to insulators (the initial block switches it). TEST C2 (LOAD before the switch, one block) and the V3 SONOS_READ decks
(insulator stack from the header) do not show it.

## TANOS (V4 reads, contain the same artifact)
| | initial | PGM | ERS |
|---|---|---|---|
| 300 K VT 1e-9 A (V4 read) | 0.4961 | 4.7448 | 0.4651 |
| 300 K estimated artifact | 0 | +220 mV | -0.6 mV |
| 77 K VT 1e-9 A (V4 read) | 0.8516 | 6.8152 | 0.9926 |
| 77 K estimated artifact | 0 | +510 mV | +71 mV |
| netcharge 300 K / 77 K (C/um) | 0 / 0 | -2.22901e-14 / -3.32196e-14 | +1.88307e-16 / -6.99422e-16 |
Max gm equal within each T (300 K 3.55e-5, 77 K 2.79e-4 A/V). TANOS VTs need a re-read of the saved .str (P/E is fine).
