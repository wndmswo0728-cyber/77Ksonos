# PF sink cause tests, TANOS 300 K, +12 V 10 ms (ATLAS-only)

## pfbar (verified): NITRIDECHARGE ... pf.barrier=@Enit, otherwise = DIAG_HF PFon
Identical to DIAG_HF PFon: netcharge and SONOS.CURR columns equal at every time step; 10 us / 1 ms / 10 ms .str (nt, n, psi)
equal to 1e-15. Giving PF.BARRIER explicitly changes nothing, so there is no sign that PF alters the trap depth used by other
terms (e.g. gate-side tunnelling) through ELEC.DEPTH. The sink is unchanged.

## noGate (INTERFACE nom.dist=0.001): refused by ATLAS
"Error : No valid tunnelling paths in DYNASONOS model / Increase NOM.DIST length" (aborted at the INTERFACE line).

## heavyGate (verified): Al2O3 MATERIAL mc=0.3 -> 10, otherwise = DIAG_HF PFon
- Gate-side tunnelling is gone: blocking-insulator current 1e-16..1e-15 -> 1e-25..2e-24 A/um; SONOS.RATES 830 at the top nitride
  row -6.8e18 -> -1.5 cm^-3/s (1 ms), -1.7e19 -> -3.7 (10 ms).
- Everything else is unchanged: netcharge equal to DIAG_HF PFon within 2e-6 at every step (10 ms: -2.09198e-14; noEmit -3.81417e-14),
  top-row nt / n / Jn / 832 equal (1 ms: nt 9.80e18, Jn 1.185e-3 A/cm2, capture 1.88e23 cm^-3/s).
- So the sink is NOT gate-side tunnelling. With the gate path removed, the electrons arriving at the top nitride row
  (blocking interface) are still captured there and still disappear (capture 1.9e23-2.2e23 cm^-3/s while nt rises only ~1e21 /s);
  with PF off they accumulate there. Cause: PF emission at the blocking-interface nitride nodes (N.I double points) removes trapped
  electrons without returning them to the nitride conduction band or to any current (interior emission returns them normally).

