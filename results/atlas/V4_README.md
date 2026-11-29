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

## Why the TANOS window is larger at 77 K (analysis of the TRNS_PGM logs and .str)
- The window difference is the Program charge (-2.23e-14 at 300 K vs -3.32e-14 at 77 K); Erase is nearly complete at both T.
- TANOS 300 K: stored charge saturates from ~1-10 us while the S/D currents stay at about -1.3e-9 A/um each up to 100 us.
  Charge balance (sum of electrode currents vs -dQ/dt of the trapped charge): balanced within tens of % for SONOS at both T
  and TANOS 77 K, but TANOS 300 K has a persistent imbalance of ~-3e-9 A/um from 1 us to 100 us (dQ/dt only 8e-12 at 100 us).
  Integral of the S/D current over the pulse: TANOS 300 K 3.6e-13 C/um (16x the stored charge), 77 K 4.2e-14 (1.3x).
  Reading: at 300 K electrons keep flowing through the stack (channel -> nitride -> gate side) while the stored charge stays
  flat; the nitride -> gate part is not in the gate electrode current (Ig ~ image current only; SONOS.CURR not logged).
- Trapped profile: TANOS blocking-side row 1.5e18 (300 K) vs 4.7e19 (77 K).
- Candidate mechanism in the model: field-enhanced Poole-Frenkel emission (PF.B 1e13, ELEC.DEPTH 1.2 eV, nitride eps 7.5):
  300 K rate 1.4e2 / 1.8e4 / 1.0e6 s^-1 at 4 / 6 / 8 MV/cm, 77 K < 1e-14 s^-1. Empty-trap nitride field at +16 V: TANOS ~8 MV/cm,
  SONOS ~5.5 MV/cm (EOT 10.0 vs 14.6 nm). Emitted electrons drift to the blocking side and leave. Not proven: check with
  SONOS.CURR (blocking insulator current) or a 300 K TANOS Program without pf.nitride.
- Model note: the TANOS "Al2O3" layer has eps 9.3 (checked from field ratios) but Eg 9.0 eV and affinity 0.9 eV, i.e. the SiO2
  band values (team deck sets no Al2O3 band parameters). Real Al2O3 has a lower barrier to the nitride.
- Open: the injection is 3.5-6x slower at 77 K from the first ns in both devices (dQ/dt at 2 ns: SONOS 8.3e-10 vs 1.4e-10,
  TANOS 3.2e-7 vs 5.7e-8 A/um). Direct/FN tunneling through SiO2 is weakly T-dependent, so this needs a check; it is why the
  SONOS window shrinks at 77 K.

## Full re-analysis (2026-11-29)
Checks: .str parsing verified (integral of q(pt-nt) over the nitride = netcharge probe to 4 digits, all 8 states; code 73 = pt-nt).
Trapped charge is uniform along the channel (interior column dVT spread <= 21 mV) for all states.
Per state (gate average, cm^-2; centroid = distance of the net charge from the tunnel-oxide interface):
| | electrons | holes | centroid | tunnel 3 rows | blocking 3 rows |
|---|---|---|---|---|---|
| SONOS 300 PGM / ERS | 5.08e12 / 1.96e12 | 1e3 / 2.2e10 | 0.59 / 0.99 nm | 68.8 / 26.5 % | 0.00 / 0.40 % |
| SONOS 77 PGM / ERS | 3.02e12 / 1.91e12 | ~0 / ~0 | 1.39 / 1.95 nm | 41.4 / 10.9 % | 2.5 / 3.1 % |
| TANOS 300 PGM / ERS | 1.36e13 / 2.0e10 | 9.3e10 / 1.3e11 | 1.81 / - nm | 26.4 / 3.0 % | 2.5 / 85 % |
| TANOS 77 PGM / ERS | 2.02e13 / 4.2e11 | ~0 / ~0 | 2.87 / 6.98 nm | 17.0 / 0.0 % | 17.2 / 99.6 % |
SONOS 300 K ERS has more electrons than PGM only in the 4 rows next to the blocking oxide (7.8e9 vs 2e6 cm^-2, 0.4 % of the ERS
electrons; uniform 1.2e17 cm^-3 along the gate, 1.7e18 at the drain-side edge): electrons injected from the n+ poly gate during
the -12 V erase (the erase field pushes nitride electrons toward the Si, so the gate is the only source there). At 77 K this
injection is hardly visible (blocking row 7.3e17 -> 7.4e17). Kinetics figure: V4_kinetics.png (TANOS 77 K erases faster than
300 K up to ~3 us, then leaves 2 %).
