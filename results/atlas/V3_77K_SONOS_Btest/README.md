# TEST B, 77 K ERS state (ATLAS-only, verified)

Decks: atlas/V3/SONOS/77/TEST_Ba_ERS_77K.in (MATERIAL ... INSULATOR after LOAD) and TEST_Bb_ERS_77K.in (stack materials
INSULATOR in the header, then LOAD). Both load the ERS state saved by SONOS_PE_77K.in (V3 run) and read statically:
solve prev at 0 V, drain 0 -> 0.1 V in small steps, gate 0 -> 2.5 V. Reference: TREAD_ERS (transient read of the same
state, V3 run, older log name).

| | TEST Ba | TEST Bb | TREAD_ERS (same state) | fresh 77 K (77fix SONOS_initial) |
|---|---|---|---|---|
| read | 0 -> 2.5 V completed | 0 -> 2.5 V completed | 0 -> 5 V | 0 -> 6 V |
| max gm (A/V) | 1.922e-4 | 1.922e-4 | 1.924e-4 | 1.922e-4 |
| VT_gm (V) | 1.7837 | 1.7837 | 1.7835 | 0.7801 |
| VT_cc 1e-9 / 1e-8 / 1e-7 A (V) | 1.6588 / 1.6813 / 1.7088 | same | - / 1.6791 / 1.7042 | 0.6555 / 0.6781 / 0.7020 |
| SS_min (mV/dec) | 22.5 | 22.5 | (floor) | 22.7 |
| netcharge (C/um) | -3.15475e-15 | -3.15475e-15 | -3.15474e-15 | 0 |
| Id at 1.8 / 2.0 / 2.5 V (A) | 6.03e-6 / 4.16e-5 / 1.38e-4 | same | 6.08e-6 / 4.17e-5 / 1.38e-4 | 1.95e-4 / 2.33e-4 / 3.28e-4 |

- The static read of the real 77 K ERS state works: trapped charge kept exactly, gm = fresh, Id equal to the transient
  read above 1e-8 A (VT_gm within 0.2 mV), and the subthreshold region is resolved down to ~1e-35 A, so the 1e-9 A
  VT (1.6588 V) can be taken.
- Ba and Bb data rows are byte-identical. In the Bb .str the stack carrier fields (codes 106, 111) are 0 (stack solved
  as insulator); in the Ba .str they equal the loaded semiconductor-stack values, so it is not certain that the
  class change after LOAD took effect. The read path also differs from the failed 77fix static read (drain ramp at
  Vg = 0 first here; 77fix stepped the gate first and stopped at 0.055 V). Which of the two made the difference is
  not separated by this test. Bb (stack certainly insulator, manual p.318) is the variant to use.
