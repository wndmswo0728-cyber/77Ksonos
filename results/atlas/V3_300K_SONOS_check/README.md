# SONOS 300 K: original deck (static reads) vs V3 deck (transient reads) - ATLAS-only

orig_*: team/tscan 300 K static reads (2026-11-25). V3_*: atlas/V3/SONOS/300/SONOS_PE_300K.in (2026-11-28; read logs named TREAD_*).
compare_orig_vs_V3_300K.png: |Id| vs Vg, VD = 0.1 V.

- Initial: identical (same static read).
- PGM / ERS: trapped charge identical (-8.3563e-15 vs -8.3566e-15, -3.2081e-15 vs -3.2081e-15 C/um); above ~1e-8 A the curves
  coincide (VT_gm -1.4 / +0.5 mV, VT 1e-7 A -5.2 / -0.4 mV). Below that the V3 log shows the gate charging current of the
  10 V/us transient read (about -1e-9 A, negative), up to 1e7 x the device current: the V3 read cannot give the 1e-9 A CCM VT
  the team uses. The V3 read is NOT usable for 1e-9 A CCM; the original static read is correct at 300 K.
