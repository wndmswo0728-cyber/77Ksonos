# TANS 300 K step test (ATLAS-only, verified)

Deck atlas/V5/TANS_STEPTEST/300/TANS_STEP_300K.in (V5 TANS 300 K Program with dt.max ramp 5e-12, 1-10 ns 5e-11, fall edge 5e-12,
0 V hold 1e-10/1e-9/1e-8). Log: TANS_TRNS_PGM_TST_temp_300.log (1073 rows; V5 run 2: 493).

| t | 0.5 ns | 1 ns | 2 ns | 10 ns | 100 ns | 1 us | 100 us | after 1 us at 0 V |
|---|---|---|---|---|---|---|---|---|
| Q test / Q run 2 | 1.0053 | 1.0098 | 0.9988 | 0.9997 | 1.0000 | 1.0000 | 1.0000 | -3.58708 vs -3.58701e-14 |

- The stored charge does not depend on the step from 2 ns on (equal to 4-6 digits): the V5 TANS 300 K result is step-converged; no rerun.
- The low "stored / injected" ratio of run 2 in the ramp (0.72) was the integration of the logged tunnel current over coarse steps
  (current changes by orders of magnitude inside one step), not lost charge: with 4x smaller steps the ratio is 0.915 and Q is unchanged.
- Post-pulse loss 19.86 % in both runs; with fine steps it equals the integrated tunnel current within 1.3 % -> real back-tunnelling
  through the 1 nm oxide, not a step error.
