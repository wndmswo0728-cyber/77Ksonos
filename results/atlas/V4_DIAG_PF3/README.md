# PF sink cause tests, TANOS 300 K, +12 V 10 ms (ATLAS-only)

## pfbar (verified): NITRIDECHARGE ... pf.barrier=@Enit, otherwise = DIAG_HF PFon
Identical to DIAG_HF PFon: netcharge and SONOS.CURR columns equal at every time step; 10 us / 1 ms / 10 ms .str (nt, n, psi)
equal to 1e-15. Giving PF.BARRIER explicitly changes nothing, so there is no sign that PF alters the trap depth used by other
terms (e.g. gate-side tunnelling) through ELEC.DEPTH. The sink is unchanged.

## noGate (INTERFACE nom.dist=0.001): not received yet.
