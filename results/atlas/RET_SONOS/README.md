# SONOS retention, RET decks (atlas/RET/SONOS/{300,77}/SONOS_RET_<T>K.in = repo), ATLAS-only, checked 2026-12-02

Both runs finished without errors (~3-4 min). Logs here: SONOS_RET_{initial,PGM,RETEN}_<T>K.log (reads, 2nd go atlas),
SONOS_RET_TRNS_Retention_<T>K.log (retention transient, 0 V, 3e8 s).

| VT at 1e-9 A (V) | 300 K | 77 K |
|---|---|---|
| initial | 0.2450 | 0.6520 |
| PGM (NIT.N 1e19) | 3.1564 | 3.5623 |
| after 3e8 s | 0.9677 | 1.7124 |
| dVT PGM / dVT 3e8 s | 2.911 / 0.723 (24.8 % kept) | 2.910 / 1.060 (36.4 % kept) |
| Q/Q0 at 3e8 s | 0.279 | 0.426 |

Checks:
- 77 K applied everywhere: initial read SS 22.9 mV/dec (300 K 91.4), saved states have 77 K bulk statistics (Ev-Ef 0.017 eV).
- Reads valid: read-log netcharge = saved state (PGM -1.0131e-14, after retention -2.823e-15 / -4.316e-15 C/um), max gm equal
  (300 K 2.448/2.450/2.454e-5; 77 K 1.925/1.930/1.975e-4), curves rigid shifts (300 K PGM 2.909-2.912, RET 0.710-0.723 V;
  77 K PGM 2.910-2.918, RET 1.04-1.09 V).
- 77 K reads have a current floor ~2-5e-13 A (64-bit; earlier -160 77 K reads went to ~1e-33 A): the RET subthreshold has one point above
  the floor (3.5e-10 A at 1.7 V), so VT(1e-9 A) is good to about +-20 mV and the RET SS (30.6) is not meaningful.
- 300 K RET read: gm peak beyond 3 V (end of the team range), so only the 1e-9 A VT is available.
- Retention transient identical to the team runs (same number of steps, Q/Q0 equal to 4 digits at every decade): the team transient was
  already at the intended temperature; the changes fixed the reads and the 77 K static part.
- Balance (charge loss vs tunnel-oxide electron current): 0.84-1.00 up to 1e4 s; after 1e4 s not checkable (the logged tunnel current exceeds the
  charge loss; CORRECTION 2026-12-03: not a solver-residual effect, the -160 runs show the same factors, see results/atlas/RET_SONOS_P160). Most of the 300 K vs 77 K difference forms after 1e4 s (Q/Q0 1e4 s 0.703 / 0.640, 3e8 s 0.279 / 0.426).
- Saved 77 K retention state: blocking-side row 3.4e19 (start 1e19; 300 K 1.5e19); VT keeps less than Q at both T (charge moved to the gate side).
