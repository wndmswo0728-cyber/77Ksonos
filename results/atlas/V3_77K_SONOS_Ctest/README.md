# TEST C1/C2, 77 K ERS state (ATLAS-only, verified)

Decks: atlas/V3/SONOS/77/TEST_C1_ERS_77K.in (no insulator switch) and TEST_C2_ERS_77K.in (3 "material ... insulator" lines
after LOAD, V4 form). Both: separate runs with the semiconductor-stack header of SONOS_PE_77K.in, LOAD of the V3 77 K ERS .str,
solve prev, drain to 0.1 V in small steps at Vg 0, gate 0 -> -2 V, logged sweep -2 -> 7 V. They differ only in the 3 lines.
Reference: STATIC_SONOS_ERS_temp_77 (results/atlas/V3_77K_SONOS_static, stack as insulators in the header).

| | C1 (no switch) | C2 (switch) | reference |
|---|---|---|---|
| sweep | -2 -> 7 V completed | -2 -> 7 V completed | -2 -> 7 V |
| max |Id| (A) | 9.9e-25 (channel never on) | 9.722e-4 | 9.722e-4 |
| max gm (A/V) | 1.2e-28 | 1.922e-4 | 1.922e-4 |
| VT 1e-9 A / gm (V) | none | 1.6588 / 1.7837 | 1.6588 / 1.7837 |
| netcharge (C/um) | -3.15475e-15 | -3.15475e-15 | -3.15475e-15 |

- C2 = reference at every point with |Id| > 1e-20 A (relative difference 0); only noise-level values (~1e-35 A) differ.
- C1 converged at every point but on a false solution with the channel off up to 7 V (same failure type as diag B7/B8 and
  cool77 v4). The drain-first order alone does not fix the 77 K static read of a charged state; the insulator switch does.
- The switch after LOAD in a semiconductor-header run takes effect (C2 differs from C1 and equals the insulator-header read).
  The nonzero stack fields in the TEST Ba .str were stored values, not evidence that the switch failed.
- Not tested here: reading in the same run right after the Program/Erase transients (V4 form); the V4 run itself tests that.
