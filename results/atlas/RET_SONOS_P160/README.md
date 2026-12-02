# SONOS retention, RET decks with simflags="-160" (atlas/RET/SONOS/{300,77}/SONOS_RET_P160_<T>K.in = repo), ATLAS-only, checked 2026-12-03

Only difference from the RET decks: `go atlas simflags="-160"` on both GO lines (decks in the upload = repo, checked by diff).
The 64-bit reference runs (re-uploaded, byte-identical to results/atlas/RET_SONOS) are compared here.
Scripts (run with python3 -I <script> <folder with 300, 77, P160_300, P160_77>): cmp_ret.py (Q/Q0 vs t), str_rows.py (trapped rows,
x = 1.5 um), reads.py (VT 1e-9 A, gm, current floor), balance.py (charge balance per decade).

## 1. The two runs start from different PGM states (NIT.N box edge)
The NIT.N box is exactly the nitride region (y -0.012 .. -0.005 um). Both runs fill 6 of the 7 nitride rows with 1e19, but not the same ones:
64-bit fills the blocking-side interface row (y -0.012) and leaves the tunnel-side row (y -0.005) empty; -160 does the reverse.
Which edge row is inside the box depends on rounding.
- Q0: -1.01311e-14 (64-bit) vs -9.90896e-15 C/um (-160); ratio 0.9781 = half-cell ratio (7 - 0.655)/(7 - 0.515 nm) = 0.9784.
- PGM VT (1e-9 A): 3.1564 vs 3.1906 V. 1-D estimate for moving the 1e19 half-cell from the blocking side to the tunnel side: +35 mV (observed +34 mV).
- First second: -160 loses 7.9 % (the filled tunnel-side row tunnels out; its half-cell is 8.1 % of the charge), 64-bit 0.03 %
  (tunnel current at 1 us 9.4e-14 vs 2.6e-18 A).
So the Q/Q0 difference is mainly the initial state, not the precision of the transient. A pure precision test would need the same NIT.N rows.

## 2. Results
| | 300 K 64-bit | 300 K -160 | 77 K 64-bit | 77 K -160 |
|---|---|---|---|---|
| VT initial (1e-9 A) | 0.2450 | 0.2450 | 0.6520 | 0.6523 |
| VT PGM | 3.1564 | 3.1906 | 3.5623 | 3.5963 |
| VT after 3e8 s | 0.9677 | 0.9314 | 1.7124 | 1.6629 |
| dVT kept | 24.8 % | 23.3 % | 36.4 % | 34.3 % |
| Q/Q0 1 s | 0.9997 | 0.9207 | 0.9997 | 0.9207 |
| Q/Q0 1e4 s | 0.7034 | 0.6263 | 0.6401 | 0.5893 |
| Q/Q0 3e8 s | 0.2787 | 0.2710 | 0.4260 | 0.4168 |
77 K keeps more charge and more dVT than 300 K at both precisions (Q/Q0 3e8 s ratio 77/300: 1.53 / 1.54).

## 3. Reads
- Current floor gone with -160: 77 K 64-bit floor 2-5e-13 A -> -160 1e-37..1e-35 A; 300 K 64-bit floor 1e-14..4e-14 A -> 6e-17 A.
  77 K -160 RET read: 1.6 V 1.47e-12 A, 1.7 V 4.71e-8 A (VT from two clean subthreshold points; 64-bit had one point above the floor).
- Valid: read netcharge = saved state (-9.90905e-15, RET -2.68515e-15 / -4.13036e-15), max gm equal per T (300 K 2.448/2.450/2.453e-5,
  77 K 1.925/1.930/1.977e-4), initial reads equal to 64-bit above the floor.

## 4. Charge balance after 1e4 s (not fixed by -160)
The logged tunnel-oxide electron current (2279) equals -dQ/dt up to ~1e3 s (balance 1.00-1.05) and then exceeds it at BOTH precisions
(integral / dQ per decade: 1e4-1e5 s 4.7 / 3.5 (300 K), 2.5 / 1.4 (77 K); 1e7-1e8 s ~4000 / ~3900 (300 K), ~5300 / ~5300 (77 K)).
So the earlier reading "current below the solver residual" (RET_SONOS README) is not supported: with -160 the source+drain noise falls from
~1e-14 A to ~1e-21..1e-26 A, yet 2279 still exceeds the charge loss by the same factors. What 2279 contains after 1e4 s is not identified.
The gate current follows the charge loss at late times in all four runs (Igate / (dQ/dt) about -0.9 from 1e6 s), so the netcharge decrease
is seen by the gate as a field change; where the electrons go after 1e4 s is not resolved by the logged currents.

## 5. Other
- -160 does not explain the run3 (make_cryo deck) 300 K value Q/Q0 3e8 s 0.634: -160 here gives 0.271 (64-bit 0.279).
- Steps: 193 vs 190 (300 K), 214 vs 212 (77 K).

## 6. Where the retained charge sits (interior.py, x = 1.5 um, rows weighted by their half-cell widths)
| | interior rows kept (6 rows) | blocking-side edge row PGM -> 3e8 s | share of the 3e8 s charge in that row |
|---|---|---|---|
| -160 300 K | 13.3 % | 0 -> 0.92e19 cm^-3 nm | 52 % |
| -160 77 K | 8.0 % | 0 -> 2.18e19 cm^-3 nm | 81 % |
| 64-bit 300 K | 15.3 % | 0.66e19 -> 0.96e19 | 52 % |
| 64-bit 77 K | 9.6 % | 0.66e19 -> 2.25e19 | 80 % |
The nitride interior loses MORE at 77 K; the larger 77 K total comes only from electrons collecting in the blocking-side edge row (no blocking
current, 2280 ~0). Nitride field in the PGM state <= 0.92 MV/cm: PF lowering ~0.27 eV (eps 7.5), so emission from 1.2 eV traps at 77 K
~exp(-0.93/kT) ~1e-61 times the prefactor (estimate) -> thermal emission cannot move electrons at 77 K. The path by which electrons reach
that row at 77 K is not identified; it forms after 1e4 s, where the logged currents do not balance.

## 7. Is it PF? (nfree.py, eimpl.py; RETEN .str = end of the 3e8 s transient with pf.nitride on)
- Free electrons in the nitride CB: PGM state (static, PF off) 1e-29..1e-33 (300 K), 1e-111..1e-127 cm^-3 (77 K) = thermal; RETEN state
  0.6..2.5e2 (300 K) and 0.1..2.5e3 cm^-3 (77 K), proportional to nt (n/nt ~1.3e-17 at 300 K, ~2.5e-17 at 77 K).
- Capture lifetime 1/(sigma v_th (Nt-nt)) ~3e-13 s, so n is in local balance with trap emission: e = sigma v_th n (Nt-nt)/nt
  (sigma 1e-14 cm^2, v_th = sqrt(3kT/m0), lattice T) = 7.4e-5 /s in every interior row, at 300 K and 77 K, 64-bit and -160 alike.
- PF formula (1e13 exp(-(1.2 - PF lowering)/kT), eps 7.5, .str field 0.05-0.29 MV/cm): 2e-6..2e-5 /s at 300 K, 1e-62..1e-58 /s at 77 K.
So the emission in the transient is a temperature- and field-independent ~7.4e-5 /s (time constant 1.35e4 s, where the redistribution
starts), not the PF formula; it also exceeds PF at 300 K. Source not identified (not SRH: nitride ni ~0; not TAU.N 1e-4 s = 1e4 /s).
Whether it is tied to the pf.nitride switch needs a retention transient with ^pf.nitride and tau.n/tau.p removed (not made).

## 8. Same floor in earlier TANOS 300 K runs (eimpl2.py on the DIAG_SINK / DIAG_RET / DIAG_HF6 .str, not stored in the repo)
Implied emission e = sigma*v_th*n*(Nt-nt)/nt with the same sigma*v_th estimate as sec. 7:
- DIAG_SINK TAU (pf.nitride off, tau.n 1e-4 s -> 1/tau = 1e4 /s): 736 /s in every row -> my sigma*v_th is 13.6x lower than ATLAS's.
- DIAG_SINK PFon 1 s / DIAG_RET PFon 1e4 s (0 V, pf.nitride on, tau present): high-field rows follow the PF formula / 12.9 (same factor);
  low-field rows level off at 7.3-7.5e-5 /s = the SONOS RET value.
- DIAG_SINK noEmit (pf.nitride off, tau removed): 7.5e-32 /s (thermal, no floor).
- DIAG_HF6 PFB3 (+12 V, pf.nitride on, pf.barrier 3 eV -> PF formula ~0): full rows 4.999995e19 vs 5.000000e19 (noEmit); the 3-5e13
  deficit gives 6-7e-5 /s -> the floor does not depend on the trap depth.
- Earlier diag R2a/R2b (77 K, pf.nitride on, tau 1e-4 s vs removed) were identical to 1 s -> tau is probably not involved (files not rechecked).
Reading: with pf.nitride on, ATLAS's trap emission has a lower limit independent of temperature, field and trap depth: 7.4e-5 /s in my units,
about 1e-3 /s with the 13x calibration (time constant ~1e3 s; sec. 7 "1.35e4 s" used the uncalibrated value). The PF formula is used where
it is larger. 1e-3 /s = 1e13 /s x 1e-16, so a limit on the exponential near 1e-16 is possible (guess, not checked). At 300 K this floor
also exceeds the PF rate in most of the SONOS nitride during retention (PF 2e-6..2e-3 /s).
