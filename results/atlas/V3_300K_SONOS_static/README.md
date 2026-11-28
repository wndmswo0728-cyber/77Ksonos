# SONOS 300 K static reads vs team original (ATLAS-only, verified)

Deck: atlas/V3/SONOS/300/SONOS_READ_300K.in (user run 2026-11-29; identical to SONOS_READ_77K.in except set temp).
Reference: team original SONOS_PRG_ERS.in reads (results/atlas/V3_300K_SONOS_check/orig_*).

| | initial new / orig | PGM new / orig | ERS new / orig |
|---|---|---|---|
| VT at 1e-9 A (V) | 0.2458 / 0.2455 | 3.0681 / 3.0679 | 1.3148 / 1.3146 |
| VT max gm (V) | 0.6075 / 0.6073 | 3.4292 / 3.4290 | 1.6772 / 1.6770 |
| max gm (A/V) | 2.443e-5 / 2.444e-5 | 2.445e-5 / 2.447e-5 | 2.444e-5 / 2.445e-5 |
| netcharge (C/um) | 0 / 0 | -8.35645e-15 / -8.35658e-15 | -3.20810e-15 / -3.20810e-15 |

Same Vg points as the original (71/71/91). Id differs by at most 0.57 % at every point, subthreshold included
(cause not separated: insulator stack, -160 precision, drain-first read order); VT within 0.3 mV.
Memory window 1e-9 A: 300 K 3.0681 - 1.3148 = 1.7533 V (original 1.7533 V); 77 K 0.6157 V (V3_77K_SONOS_static).
Plot: static_reads_300K_vs_77K.png (left: new 300 K lines with original markers; right: 77 K).
