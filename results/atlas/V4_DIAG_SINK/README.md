# Emission-conservation test at 0 V, TANOS 300 K Program state held 1 s (ATLAS-only, verified)

Decks: atlas/V4/DIAG_SINK/TANOS/300/DIAG_SINK_TANOS_300K_{PFon,noEmit,TAU}.in (uploaded copies identical; 8.6-9.2 min, no errors).

| run | Q(start) C/um | Q(1 s) | loss | integral of SONOS.CURR tunnelling current | terminal currents |
|---|---|---|---|---|---|
| noEmit | -2.22889e-14 | -1.73996e-14 | 4.89e-15 (22 %) | -5.03e-15 (out to the channel) | small |
| PFon | -2.22889e-14 | -1.73969e-14 | 4.89e-15 | -5.03e-15 | = noEmit |
| TAU (1e4 /s) | -2.22686e-14 | -2.03090e-14 | 1.96e-15 | -6.86e-13 (steady -6.5e-13 A/um) | ~1e-16 A/um |

- PFon = noEmit within 2.7e-19 C/um: at 0 V the nitride field is only 0.1-1.7 MV/cm (.str), Eq. 3-590 gives <= 0.1 /s, so PF
  emission does nothing in 1 s. The test did not reach the emission regime: the PF sink seen during Program (V4_DIAG_PF) is
  neither confirmed nor rejected here. (My design assumed ~3 MV/cm at 0 V.)
- The first-second 300 K retention loss (22 %) is back-tunnelling to the channel; its integral matches the charge loss within 3 %.
- TAU: a steady nitride -> channel tunnelling current of 6.5e-13 A/um with almost no loss of trapped charge and no terminal current:
  with strong emission the DYNASONOS electron bookkeeping is inconsistent here as well.
