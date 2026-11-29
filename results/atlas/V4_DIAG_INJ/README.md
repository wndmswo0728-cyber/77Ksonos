# V4 injection diagnostic, SONOS Program 0-10 ns (ATLAS-only, verified; cause analysis = calculation from ATLAS outputs)

Decks: atlas/V4/DIAG_INJ/SONOS/{300,77}/DIAG_INJ_SONOS_<T>K.in (uploaded copies identical to the repo).
Log columns (20): time, then cgate/source/drain/substrate (V, Vint, I), 2232, 2233, 2279 SONOS Tunnelling Insulator Electron
Current, 2280 Blocking Insulator Electron Current, 2281/2282 hole currents, 3000 netcharge (C/um). 2232 = 2279, 2233 = 2280.

- netcharge(t) identical to the V4 Program logs (max rel diff 0).
- Channel -> nitride electron current (2279), 1-10 ns: 8.27e-10 (300 K) vs 1.377e-10 (77 K): 6.0x lower at 77 K, constant in time.
- Its time integral equals -netcharge to 4 digits; blocking current 1e-24 / 1e-15, hole currents < 1e-35: every injected
  electron is trapped. The 77 K Program deficit is the injection current itself, not capture or loss.
- 1 ns .str (x = 1.5 um, Vg 16 V): tunnel-oxide field 1.094e7 vs 1.097e7 V/cm (equal); transmission at the Si Ec equal
  (1.7e-9 vs 2.1e-9, WKB m 0.3); Si surface Ec - Ef = -0.1008 eV (300 K) vs -0.0455 eV (77 K), n_s 1.32e21 vs 3.35e21.
- Eq. 3-564 (Tsu-Esaki, manual) with these band edges gives J(300)/J(77) = 6.10 (ATLAS 6.01). Mean tunnelling energy above
  Ec 61.7 vs 18.8 meV. Cause: Boltzmann statistics (decks have no FERMIDIRAC) put Ef - Ec = kT ln(n/Nc) = 99.6 / 45.3 meV,
  so the electron supply shrinks with T. A degenerate (Fermi-Dirac) electron gas with the same n_s has Ef - Ec of hundreds of
  meV at both T (3-D estimate 406 / 759 meV): its supply is set by the density, not by T. The 6x is a statistics artefact.
- Not yet tested: the same decks with FERMIDIRAC on the MODELS lines (both T).
Scripts: diag_inj.py, tsu.py (need strlib.py; arguments: scratch folder with strlib, upload folder).
