# Fermi-Dirac injection test, SONOS Program 0-10 ns (ATLAS-only, verified)

Decks: atlas/V4/DIAG_FD/SONOS/{300,77}/DIAG_FD_SONOS_<T>K.in (uploaded copies identical; 13.9 / 24.4 min, no errors) =
DIAG_INJ + FERMIDIRAC on the three MODELS lines.

| channel -> nitride current (A/um), 1-10 ns | 300 K | 77 K | ratio 300/77 |
|---|---|---|---|
| Boltzmann (DIAG_INJ) | 8.27e-10 | 1.377e-10 | 6.01 |
| Fermi-Dirac (DIAG_FD) | 3.45e-9 | 3.80e-9 | 0.91 |

- 1 ns .str (x = 1.5 um): Si surface Ef - Ec 198.5 meV (300 K) / 204.4 meV (77 K) with Fermi-Dirac (Boltzmann 100.8 / 45.5 meV);
  tunnel-oxide field 10.88 / 10.86 MV/cm. Integral of the current = -netcharge (4 digits) at both T.
- Confirms the DIAG_INJ diagnosis: with degenerate statistics the injection is nearly T-independent (77 K 10 % higher).
  Fermi-Dirac also raises the 300 K injection 4.2x, so all P/E results (both T) change.
