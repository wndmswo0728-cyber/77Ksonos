# TEST NITREAD 77 K ERS (ATLAS-only) - INVALID: generator parser bug (coordinates one node off), see CLAUDE.md

Deck: atlas/V3/SONOS/test_nitread/TEST_NITREAD_ERS_77K.in (user run 2026-11-28, deck identical to the repo copy).
Trapped charge of the 77fix ERS state copied with SOLVE NIT.N/NIT.P (15 rows x 3 x-boxes, 4 passes) into a fresh
device, static read 0 -> 7 V and 0 -> -2 V (from the saved 0 V state).

| | NIT.N static read | real ERS state, transient read (T77fix_ERS) | fresh (77fix SONOS_initial) |
|---|---|---|---|
| read range | -2 .. 7 V, completed | 0 .. 5 V | 0 .. 6 V |
| max gm (A/V) | 1.925e-4 | 1.924e-4 | 1.922e-4 |
| VT_gm (V) | 1.8292 | 1.7833 | 0.7801 |
| VT_cc 1e-9 / 1e-8 / 1e-7 A (V) | 1.7043 / 1.7339 / 1.7634 | - / 1.6788 / 1.7040 | 0.6555 / 0.6781 / 0.7020 |
| netcharge (C/um) | -3.352e-15 | -3.155e-15 | 0 |

Result: the static read works at 77 K for the NIT.N-built state (gm = fresh), but the copied charge is 6.3 % larger
than the real state, so VT is 46 mV (gm) / 59 mV (1e-7 A) higher. Cause of the excess not identified.
