# V5 run 2 (tau removed, pulse-end saves, TANOS PGM read 2 -> 9 V): SONOS 300/77 K, TANOS 300 K, TANS 300 K (ATLAS-only, verified)

Decks = repo atlas/V5/<DEV>/<T>/<DEV>_<T>K.in (uploaded copies identical). No ATLAS errors (one transient FlexNet licence message in the
SONOS 77 K run, licence then obtained). Wall time (part 1 + part 2 reads): SONOS 300 K 3.30 + 0.24 h, SONOS 77 K 7.59 + 0.21 h,
TANOS 300 K 4.16 + 0.28 h, TANS 300 K 4.38 + 0.23 h. Logs renamed <DEV>_{initial,PGM,ERS}_temp_<T>.log (reads), <DEV>_TRNS_{PGM,ERS}_temp_<T>.log.
Scripts: run2.py (reads), run2b.py (.str integrals, balance, steps; .str files not stored here).

| | SONOS 300 K | SONOS 77 K | TANOS 300 K | TANS 300 K |
|---|---|---|---|---|
| VT initial (1e-9 A) | 0.2458 | 0.6557 | 0.4961 | 0.4101 |
| VT PGM | 4.7360 | 5.2395 | 7.7673 | 5.8595 |
| VT ERS | 2.2655 | 3.0958 | 0.5051 | 0.4093 |
| MW (1e-9 A) | 2.471 | 2.144 | 7.262 | 5.450 |
| MW (max-gm VT) | 2.469 | 2.141 | (PGM gm peak beyond 9 V) | 5.452 |
| Q PGM (C/um) | -1.3587e-14 | -1.4420e-14 | -4.4555e-14 | -3.5870e-14 |
| Q ERS (C/um) | -6.207e-15 | -7.885e-15 | -9.7e-17 | -5.48e-16 |
| removed by Erase | 54.3 % | 45.3 % | 99.8 % | 98.5 % |
| max gm init/PGM/ERS (A/V) | 2.443/2.445/2.444e-5 | 1.921/1.923/1.921e-4 | 3.545/3.523*/3.545e-5 | 4.404/4.406/4.394e-5 |

## Checks
- Trapped holes: ~0 in every saved state (SONOS 300 K ERS 3e-8 /um, TANS ERS 32 /um) vs 587-14967 /um in the tau-bug run (V5_300K). The
  tau.p term created the holes. With tau removed: SONOS 300 K VT_ERS 1.33 -> 2.27 V, MW 3.36 -> 2.47 V; TANOS no over-erase (VT_ERS = initial
  + 9 mV). Program values change little (SONOS 4.69 -> 4.74 V, TANOS 7.55 -> 7.77 V).
- Reads: every state curve is a rigid shift of the initial curve (spread <= 3 mV at 300 K, <= 22 mV at 77 K between 1e-12 and 1e-6 A),
  max gm equal; SONOS 300 K initial = team. 77 K non-monotonic points only below 2e-32 A (numerical floor). SS 300 K: SONOS 91.8,
  TANOS 81.9, TANS 77.7 mV/dec; 77 K SONOS 22.7-24.7.
- 77 K: no slowdown (Program 312 steps = 300 K, Erase 585 vs 479), tunnel hole current <= 1e-22 A/um.
- Electron balance (stored / injected, step-end rule): Program SONOS 0.980 / 1.015 (300 / 77 K), TANOS 0.978; Erase 1.01-1.04.
- SONOS 77 K vs 300 K: Program charge +6 % at 77 K but deeper (centroid from the tunnel oxide 1.71 vs 0.88 nm; at 300 K the 5 tunnel-side
  rows are full); Erase removes the rows next to the tunnel oxide, so 45 vs 54 % is removed and the 77 K MW is smaller (2.14 vs 2.47 V).
- TANS 300 K: (1) during the 1 ns gate ramp the injection reaches 1.2e-4 A/um and only 72-75 % of it is stored (dt 2e-11 s); overall
  Program stored/injected 0.86 -> TANS Program charge uncertain by up to ~15 % (ramp step, not checked). (2) In the fall edge + 1 us at
  0 V the charge drops 20 % (-4.476 -> -3.587e-14 C/um, back-tunnelling through 1 nm SiO2, peak 4.3e-6 A/um); SONOS/TANOS lose 0.003-0.07 %.
  The TANS PGM read is the state 1 us after the pulse.
- TANOS PGM read 2 -> 9 V: VT(1e-9 A) 7.77 V inside the range; max gm still at the sweep end (gm-VT not valid for this state).
- Pulse-end .str (*_pulse_*): gate at +16 / -12 V, tunnel-oxide field 7.8-10.3 MV/cm (PGM), 8.6-13.6 MV/cm (ERS). Current density map:
  the nitride shows the injected electron flow (SONOS PGM ~1e-3 A/cm2 at the channel centre, log 3.5e-3) and the channel current; inside
  the tunnel oxide |J| is ~0 (DYNASONOS tunnelling is not a nodal current in the oxide). The tunnelling current itself: TRNS log sonos.curr.

## Other data (not Id-Vg), all 5 saved states per run (run2c.py)
- Band bending vs charge: Gauss law across the nitride (x = 1.5 um) holds in every state incl. the pulse-bias .str (<= 1 %); pulse states:
  PGM Si surface inverted (psi_s - psi_b +1.1..+1.3 V), ERS accumulated (-0.3..-0.5 V); 0 V PGM states accumulated, ERS between.
- netcharge(t): monotonic in every Program/Erase; .str integrals = log values.
- Holes: TANS Erase injects 5.0e-18 C/um of holes (peak 1.2e-8 A/um at the end of the 1 ns ramp) = trapped holes in the ERS .str (5.2e-18):
  consistent. Other devices ~0.
- TANS: at the pulse end all rows from the tunnel oxide to -5.2 nm are full (5e19); after the fall edge + 1 us at 0 V the rows -1.00..-1.84 nm
  (first ~0.8 nm of nitride) are empty and -2.04 nm partly -> the 20 % post-pulse loss is back-tunnelling from these rows.
- SONOS 300 K Erase: the two blocking-side rows gain electrons (2.4e11 -> 2.8e16, 1.2e12 -> 1.3e15 cm^-3): gate injection through 8 nm SiO2,
  integral of the blocking current -3.4e-18 C/um (0.05 % of the Erase charge). Not at 77 K (-8.8e-20).
- TANOS Erase: rows 1.3-2 nm from the tunnel oxide keep 1e12-8e15 cm^-3 while the deeper rows are emptied (blocking-interface row 1.4e18);
  same shape in V4. Path that empties the deep rows not identified. Total ERS charge -9.7e-17 C/um (VT = initial + 9 mV): no effect on MW.
- SONOS 77 K Program: deeper profile, blocking-interface row 3.5e18 above its neighbours (1.2e18): pile-up at the blocking oxide; 300 K
  profile decays to 2.4e11 there. Cause not tested.
- TANOS Program fills 12 of 15 nitride rows to the trap density (5e19): the TANOS PGM state is limited by Nnit; TANS 10 rows full.
- Lateral uniformity (x 1.05-1.95 um, rows > 1e15): max/min 1.02-1.19 (PGM), up to 1.31 (SONOS 77 K ERS) and 1.59 (TANOS ERS, few electrons).
- 0 V .str current density: max |J| at the Si surface near a gate edge (TANS PGM 6 A/cm2, TANOS 0.8, SONOS 2e-3); nitride/blocking ~0.

## Figures (plots/, plot_v5run2.py; TonyPlot-like views)
fig1_IdVg (log Id-Vg, 3 states), fig2_netcharge (Program / Erase vs time), fig3_trapped_map (2-D trapped electrons, PGM/ERS at 0 V),
fig4_trapped_cut (x = 1.5 um: end of the +16 V pulse, PGM 1 us later, ERS), fig5_band (Ec/Ev at x = 1.5 um: 0 V states and pulse ends),
fig6_current_map (2-D |J| at the end of the +16 V / -12 V pulses). The .str files are read from the uploads (not stored in the repo).

## TANS 77 K (added 2026-12-02; deck = repo, 7.91 + 0.24 h, no errors)
VT 1e-9 A init/PGM/ERS 0.7432 / 4.7428 / 0.7445 V, MW 3.998 V (300 K 5.450), SS 20.5 mV/dec, gm equal (3.46e-4). Program charge at the pulse
end -3.448e-14 (300 K -4.476e-14), after the 1 us at 0 V -2.697e-14 (-21.8 %; 300 K -19.9 %). Up to 10 ns 77 K = 300 K (3.10 vs 3.12e-14);
the slow growth 10 ns - 100 us is weaker at 77 K (+0.35 vs +1.36e-14; cause not tested). Erase removes 98.0 % (300 K 98.5 %).
Program stored/injected 0.993; Erase hole injection max 1.1e-8 A/um (as 300 K). TANS step test: V5 steps converged (V5_TANS_steptest).

## Why TANS 77 K stores less but SONOS 77 K stores more (added 2026-12-02; from the logs and pulse-end .str, no new run)
Pulse-end .str (+16 V, x = 1.5 um), energies vs the Si surface electron Fermi level (= 0 eV; FD n gives Ef - Ec 0.196 / 0.234 eV):
| | Si Ec | nitride Ec at the tunnel interface | tunnel-oxide field |
|---|---|---|---|
| SONOS 300 / 77 K | -0.148 / -0.156 | -0.932 / -0.936 (below Ef) | |
| TANS 300 / 77 K | -0.192 / -0.232 | +0.344 / +0.077 (above Ef: 13.3 / 11.6 kT) | 10.34 / 12.41 MV/cm |
Si->nitride CB step in the decks ~1.56 eV (= nitride Ec - Si Ec + E_ox t_ox for both TANS runs). A 1 nm oxide drops only 1.0-1.2 V, so once
charge is stored the nitride CB at the tunnel interface lies above the Si electrons and injection needs thermal energy; a 3 nm oxide drops
more than 1.56 V (SONOS: nitride CB 0.93 eV below Ef, plain tunnelling).
Signature: TANS stored charge grows log-linearly from 10 ns to 100 us with slope 3.36e-15 (300 K) / 8.23e-16 C/um per decade (77 K), ratio
4.08 vs T ratio 3.90 (thermionic charging: J ~ exp(-dE/kT), dE grows with Q -> dQ/dlog t ~ kT); dQ/dE equal at both T (5.6 / 5.4e-14 C/um/V).
SONOS: no log-linear regime, slope ratio 300/77 0.94. Pulse-end TunE ratio 300/77 3.3 vs (300/77)^2 exp(-dE/kT) estimate 2.7.
Secondary at 77 K: charge travels to the blocking side (top row 5e19), 17-25 % of TunE leaves through Al2O3 from 100 ns, and charge near the
gate gives less VT per charge (MW ratio 0.73 vs charge ratio 0.77). Not tested: how much ATLAS tunnels through the nitride part of the barrier.

## TANOS 77 K (added 2026-12-02; deck = repo, part 1 21.4 h + reads 0.24 h, no errors; logs TANOS_*_temp_77.log)
VT 1e-9 A init/PGM/ERS 0.8516 / 7.9082 / 0.9751 V, MW 6.933 V (300 K 7.262). Reads: max gm equal for the three states (2.785/2.794/2.783e-4),
rigid shifts (PGM 7.050-7.069 V, ERS 0.123-0.136 V over 1e-12..1e-5 A; spread = interpolation over 0.1 V steps with 20 mV/dec), SS 20-21 mV/dec,
non-monotonic points only at the 1e-33 A floor. PGM VT inside the 2 -> 9 V range (gm peak reached at 77 K; at 300 K the gm peak is at the end).
- Program: charge at the pulse end -4.4597e-14 (300 K -4.4587e-14), after the 0 V microsecond -4.4572 / -4.4555e-14. 77 K ahead by 9-11 % from 1 ns
  to 10 us (TunE 77/300 1.05-1.14: nitride CB at the tunnel interface -1.15 / -1.06 eV, below the Si Fermi level as in SONOS -> no thermal barrier,
  prediction confirmed). From ~10 us the 77 K electrons reach the blocking interface (top row 5.0e19 vs 2.7e18 at 300 K) and leave through Al2O3:
  blocking electron current 1.25e-10 (10 us) / 4.0e-11 A/um (100 us) vs <1e-15 at 300 K; 37 % of the 10-100 us injection goes to the gate (300 K 0 %),
  so the charges meet at 100 us. Stored/(injected - to gate) 0.96-0.99 (300 K 0.95). Centroid 3.34 vs 2.81 nm from the tunnel oxide -> dVT_PGM
  7.057 vs 7.271 V for the same charge.
- Erase: 97.1 % removed (300 K 99.8 %); residual -1.31e-15 C/um sits in the blocking-interface row (2.0e19 vs 1.4e18 at 300 K; centroid 7.0 nm)
  -> ERS VT 0.123 V above initial (300 K 0.009). Hole currents ~1e-21 A/um.
- Steps: Erase 100-500 us segment 2836 steps at 77 K vs 292 at 300 K (dt 3e-8..4e-7 s, far below dt.max 2e-5: ATLAS's own step control; cause not
  identified; smaller steps do not reduce accuracy). Other segments equal to 300 K.
- The gate leakage at 77 K goes through Al2O3 with SiO2 band values (team decision pending), so its size depends on that choice.

## 77 K MW change split into Program and Erase parts (added 2026-12-02; reads + .str of run 2, no new run)
dVT = VT(1e-9 A) - VT_init; dMW = dVT_PGM change - dVT_ERS change (77 K minus 300 K):
| | dVT_PGM 300 / 77 K | dVT_ERS 300 / 77 K | dMW = PGM part + ERS part | PGM centroid from tunnel ox 300 / 77 K |
|---|---|---|---|---|
| SONOS | 4.490 / 4.584 | 2.020 / 2.440 | -0.327 = +0.093 - 0.420 | 0.82 / 1.68 nm (Erase removes 57.5 / 47.5 %) |
| TANOS | 7.271 / 7.057 | 0.009 / 0.123 | -0.329 = -0.215 - 0.114 | 2.81 / 3.34 nm (residual in the blocking row) |
| TANS | 5.449 / 4.000 | -0.001 / 0.001 | -1.452 = -1.450 - 0.002 | 3.42 / 3.99 nm |
Model ingredients (manual DYNASONOS p.312-314): capture rate SIGMAT.N * v_th * n * (NT.N - nt), v_th = sqrt(3kT/(M.VTHN m0)) with the lattice T
(manual p.133; nitride M.VTHN not set -> DOS mass 0.54 from nc300 1e19: v_th 1.59e7 / 8.0e6 cm/s at 300 / 77 K); sigma 1e-14 and mun 0.1 fixed.
Capture length mu*E/(sigma*v_th*Nt) with E ~6 MV/cm: 0.75 / 1.5 nm (300 / 77 K) ~ the SONOS centroids 0.82 / 1.68 nm. Program injection
(manual p.313): tunnelling only at energies above the channel CB into the nitride CB; "tunnelling directly into the nitride traps is not possible
in this band lineup" -> the TANS thermal barrier. SONOS/TANOS: the 77 K MW loss comes from the deeper charge (v_th(T) assumption); TANS: from
the injection rule + band offsets.
