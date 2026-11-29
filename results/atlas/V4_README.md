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

## Physics checks inside the V4 results (no reference to earlier runs)
Charge -> VT check: dVT expected from each saved state's own trapped-charge profile (1-D, column average, eps SiO2 3.9,
Si3N4 7.5, Al2O3 9.3; script V4_selfcheck_charge_vs_vt.py) vs dVT of the V4 read (VT 1e-9 A minus initial):
| | expected | V4 read | difference |
|---|---|---|---|
| SONOS 300 K PGM / ERS | 2.8219 / 1.0708 | 3.2227 / 1.0708 | +400.8 / 0.0 mV |
| SONOS 77 K PGM / ERS | 1.6208 / 1.0044 | 1.8031 / 1.0134 | +182.3 / +9.0 mV |
| TANOS 300 K PGM / ERS | 4.0214 / -0.0327 | 4.2487 / -0.0310 | +227.3 / +1.8 mV |
| TANOS 77 K PGM / ERS | 5.4410 / 0.0713 | 5.9636 / 0.1410 | +522.6 / +69.7 mV |
The 1-D estimate matches the verified SONOS static reads within 2 mV (2.8223, 1.0690, 1.6188, 1.0031 V), so the
PGM reads are off by the amounts above. Derived TANOS VT (1e-9 A, initial read + 1-D dVT, not a read):
300 K 0.496 / 4.518 / 0.463 V (MW 4.05 V), 77 K 0.852 / 6.293 / 0.923 V (MW 5.37 V).

Trends that match device physics: VT_init rises on cooling (+0.41 SONOS, +0.36 TANOS); SS 90.8 -> 22.7 (SONOS) and
81.4 -> 20.7 mV/dec (TANOS), ratio ~4 = T ratio; max gm x7.9 at 77 K; gm TANOS/SONOS 1.45 = EOT ratio 1.47 (14.6/10.0 nm);
off current 1e-16 A -> numerical zero; TANOS programs and erases far more than SONOS; max gm equal for all states at one T.
Kinetics: injection at 77 K is 3.5-6x slower from the start in both devices (charge at 10 ns / 10 us). SONOS 300 K is
still rising at 100 us, so 77 K ends lower (-4.97 vs -8.36e-15). TANOS 300 K saturates from ~10 us (-2.10 -> -2.23e-14),
77 K keeps rising to -3.32e-14: a loss process at 300 K that is weak at 77 K (not identified). Open: TANOS 77 K SS of
the PGM/ERS reads 25.5 / 30.8 vs 20.7 mV/dec (300 K equal) - check after a correct re-read.

## Bands, trapped charge, current density (saved 0 V states, x = 1.5 um; figure V4_bands_trapped.png)
Field codes (checked against physics in the initial 300 K state): 114/113 Ec/Ev, 100 potential, 106/107 n/p, 169/168 trapped
e/h, 108/211/210 |J| total/electron/hole, 103 |E|, 513 region, 77/78 Eg/affinity, 124 lattice T.
- Si surface at 0 V: initial depleted (psi_s - psi_b 0.53 V SONOS 300 K), PGM accumulated (p 1.7e19 SONOS 300 K, 8.2e20 TANOS
  77 K), ERS near flat band (SONOS) or = initial (TANOS). Nitride bands raised in proportion to the trapped charge.
- Trapped e/h within NT.N 5e19 / NT.P 1e19 everywhere. SONOS 300 K PGM fills the tunnel-side rows (4.9e19), 77 K spreads into
  the nitride and piles at the blocking row (7.3e17 vs 6.4e10). TANOS blocking row: 300 K 1.5e18, 77 K 4.7e19. SONOS 300 K ERS:
  tunnel rows emptied, holes to 3e17, blocking row gains 1.2e17 (gate injection); 77 K: only two rows emptied, holes ~1e9.
  TANOS 300 K ERS: electrons removed, holes 1e17-3e17 (net +); 77 K: blocking row keeps 1.2e19, holes ~1e10. TANOS 300 K PGM has
  holes up to 3.6e18 at the tunnel row. Tiny negative values (-2e11) = numerical noise.
- Current density: nitride <= 1.6e-9 A/cm2, oxides ~0. The Si-surface |J| of the PGM states (2e-3 to 9 A/cm2) is 1e-12..3e-10
  of the drift term q p mu E (mu 100) in the accumulation layer: numerical residue of the drift/diffusion balance, not a physical
  current (initial/ERS states with low surface p show ~0).
