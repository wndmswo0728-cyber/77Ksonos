# QUASI test (DIAG_PF7), TANOS 300 K (ATLAS-only, verified)

Decks: atlas/V4/DIAG_PF7/TANOS/300. Each is a base run with " ^quasi" appended to every METHOD line.

| deck | base | result |
|---|---|---|
| DIAG_HF7_TANOS_300K_QOFF | DIAG_HF PFon (+12 V, 10 ms) | same 109 time points; netcharge equal to the last digit (Q 10 ms -2.09198e-14) |
| DIAG_PF7_TANOS_300K_QOFF_PFon | DIAG_PF PFon (fresh +16 V Program, 100 us) | same 94 time points; Q 100 us -2.229134491e-14 = base |
| DIAG_PF7_TANOS_300K_QOFF_PFoff | DIAG_PF PFoff | same 94 time points; Q 100 us -3.697543402e-14 = base |

^QUASI has no effect on these runs. The time-step loss of the trap update (results/atlas/V4_DIAG_PF6) is not the METHOD QUASI
approximation. No rto.xml was in this upload, so any ATLAS warning on the ^quasi lines is unknown.

The manual has no other DYNASONOS time-integration option: the SONOS parameter table lists only INTERFACE, LOG, MODELS, OUTPUT, PROBE,
REGION and SOLVE items. The remaining ATLAS-side control is the step size (METHOD DT.MAX).
Next: atlas/V4/DIAG_PF8 (fixed small steps over the first 2 us of the +16 V Program, PF on / off, plus a dt convergence check).
