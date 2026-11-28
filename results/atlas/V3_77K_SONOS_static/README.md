# SONOS 77 K static reads (ATLAS-only, verified)

Deck: atlas/V3/SONOS/77/SONOS_READ_77K.in (user run 2026-11-29). Gate stack as insulators, LOAD of the initial/PGM/ERS
states saved by SONOS_PE_77K.in (V3 run), original read ranges, drain to 0.1 V in small steps at Vg 0 first.

| | initial | PGM | ERS |
|---|---|---|---|
| read range | -1 -> 6 V, completed | 1 -> 8 V, completed | -2 -> 7 V, completed |
| VT at 1e-9 A (V) | 0.6557 | 2.2745 | 1.6588 |
| VT at 1e-8 / 1e-7 A (V) | 0.6784 / 0.7025 | 2.2967 / 2.3345 | 1.6813 / 1.7088 |
| VT max gm (V) | 0.7803 | 2.4001 | 1.7837 |
| max gm (A/V) | 1.921e-4 | 1.923e-4 | 1.922e-4 |
| SS min (mV/dec) | 22.7 | 22.2 | 22.5 |
| netcharge (C/um), first = last | 0 | -4.97106e-15 | -3.15475e-15 |

Checks: max gm equal for all three states; netcharge unchanged during each read and equal to the saved states;
VT_gm equal to the earlier reads of the same states (transient reads PGM 2.3998, ERS 1.7835 V; static fresh 0.7801 V).
The -2 V excursion with trapped charge, which failed at 77 K with the semiconductor stack (diag B7/B8), works here.

Memory window at 77 K: 1e-9 A 2.2745 - 1.6588 = 0.6157 V; max gm 2.4001 - 1.7837 = 0.6164 V.
(300 K original static reads: 1e-9 A 3.0679 - 1.3146 = 1.7533 V; max gm 3.4290 - 1.6770 = 1.7520 V.)
300 K run of SONOS_READ_300K.in: not received yet.
