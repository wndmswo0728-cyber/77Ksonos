# SONOS step check PD50 with FERMIDIRAC on every region (ATLAS-only, verified; superseded deck form)

Decks: first version of atlas/V5/SONOS/{300,77}/SONOS_<T>K_PD50.in (V5 Program to 100 us, D50 steps, FERMIDIRAC on every MODELS
line, no emission). Logs here. The PD100 partners were stopped/not used (deck form changed, see below).

| | 300 K | 77 K |
|---|---|---|
| log rows (steps) | 1466 (expected ~300) | 334 (as expected) |
| steps 1-10 us / 10-100 us | 613 / 639 (dt down to 2e-11 s) | 48 / 72 |
| tunnel-oxide hole current | from 3.3-3.5 us: up to 1.1e-8 A/um, sign changes | <= 4e-26 A/um |
| stored charge | not monotonic (185 steps lose electron charge, e.g. -4.21e-15 -> -3.47e-15 C/um at 3.5-4.3 us) | monotonic |
| Q(100 us) (C/um) | -1.447e-14 (contaminated, not usable) | -1.442e-14 |

- 300 K: the same non-physical hole current as DIAG_PF8 ON_dt1n_FD (TANOS, PF on), here with PF OFF -> the hole runaway is tied to
  FERMIDIRAC, not to PF. Terminal currents change sign with it; ATLAS cuts the time step, so the run is ~5x longer.
- 77 K: clean. Q(100 us) with FD -1.442e-14 vs -4.97e-15 C/um without FD (V3/77fix) -> the 77 K injection deficit was the Boltzmann
  statistics (DIAG_INJ/DIAG_FD). Blocking electron current 2.9e-14 (77 K) vs 4e-24 A/um (300 K), <= 1e-5 of the injection.
- Change (2026-12-01): FERMIDIRAC only in silicon (MODELS MATERIAL=silicon), stack materials Boltzmann; regenerated all V5 decks.
