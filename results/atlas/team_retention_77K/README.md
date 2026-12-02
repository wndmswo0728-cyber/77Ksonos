# Team retention decks run with `set temp=77` (uploaded 2026-12-02; ATLAS-only, checked by me)

Decks = the team 300 K retention decks (results/atlas/team_retention_300K) with only `set temp=300 -> 77` (TANS also _temp_ names).
4-7 min each, finished to 3e8 s.

What ran at 77 K:
- Initial read, NIT.N 1e19 injection and PGM read ran at 300 K: the only `temperature=@temp` is on the retention MODELS line. The "77 K"
  initial logs are identical to the 300 K ones (SS 91.2 / 81.5 / 77.1 mV/dec, header z 300).
- Retention transient: log header z 77; the saved RETEN .str has 77 K silicon statistics (deep bulk Ev - Ef 0.0171 eV, n 1.9e-54 cm-3;
  300 K: 0.120 eV, 2.1e3). The MODELS line sits after CONTACT/METHOD (the order that gave mixed 77/300 K reads in V2, TEST_O1), and the
  post-retention read is invalid, so a full 77 K application cannot be confirmed by SS.
- Post-retention reads INVALID (as at 300 K): solver warnings only in the read lines 167-172 (linear solver internal error, TANOS NaN).

| Q/Q0 | 1e2 s | 1e4 s | 1e6 s | 3e8 s (300 K team) |
|---|---|---|---|---|
| SONOS 77 K | 0.974 | 0.640 | 0.471 | 0.426 (0.279) |
| TANOS 77 K | 0.984 | 0.687 | 0.538 | 0.510 (0.326) |
| TANS 1 nm 77 K | 0.679 | 0.533 | 0.447 | 0.421 (0.179) |

- Charge balance vs the tunnel-oxide electron current: 0.90-1.07 up to 1e4 s; after 1e4 s not checkable (same as 300 K).
- 77 K keeps more after ~1e4 s (direction of Hur 2023); SONOS loses more than 300 K up to 1e4 s (0.640 vs 0.703).
- Saved 77 K RETEN state: tunnel-side rows emptied, blocking-side row 3.4e19 (SONOS) / 3.9e19 (TANS) from 1e19 at the start (300 K: 1.5e19).
  Same unexplained pile-up as our earlier 77 K retention (run3: 3.3e19).
- Comparison base: our earlier make_cryo retention gave 77 K 0.453 / 300 K 0.634 (SONOS, 3e8 s); team decks 77 K 0.426 / 300 K 0.279.
  The 77 K values agree; the 300 K values do not. Whether 77 K retains more than 300 K therefore depends on which 300 K run is right.
