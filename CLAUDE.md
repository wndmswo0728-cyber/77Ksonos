# 77 K TANS retention project — notes for Claude Code

Answer the user in Korean.

## Goal
Show with Silvaco ATLAS 5.36.0.R (DeckBuild/TonyPlot) plus a Python model that TANS
(TaN/Al2O3/Si3N4/1 nm SiO2/Si), whose retention is weak at 300 K, keeps its memory
window for 10 years at 77 K. Compare SONOS, TANOS and TANS at 300 K and 77 K.
Reference paper: Hur et al., "Cryogenic Storage Memory with High-Speed, Low-Power, and
Long-Retention Performance", Adv. Electron. Mater. 2023, 9, 2201299 (SONS without tunnel
oxide; RT window closes in about 1 year or less than 10 years; at 77 K open beyond 10 years;
extrapolation current = alpha - beta*ln(t + gamma); cause: suppressed thermally activated
charge loss).

## Fixed parameters (team, all three structures)
Nsub = 1e17 cm^-3, Nnit = 5e19 cm^-3, Enit = 1.2 eV, Tbox = 3 nm (TANS 1 nm native oxide),
blocking 8 nm (SiO2 for SONOS, Al2O3 for TANOS/TANS), nitride 7 nm, Lg = 1 um,
gate work function 4.05 eV (SONOS) / 4.5 eV (TANOS, TANS), PGM +16 V 100 us,
ERS -12 V 500 us, read VD = 0.1 V, retention 3e8 s at 0 V.

## Layout
- `atlas/original_300K/` team's 300 K decks. Never edit.
- `atlas/make_cryo_decks.py` -> `atlas/decks/<DEV>_{PRG_ERS,retention}_{300K,77K}.in`.
  The 300 K and 77 K decks differ only in `set temp=` and output prefixes. Temperature
  models are ADDED to the originals (pf.nitride, fermidirac, incomplete ioniz, cvt,
  bbt.kl, trap.tunnel, temperature= on every MODELS). Other changes: solve init sonos,
  common read sweep -2..8 V / 0.1 V (speed; gm rises again above ~6 V), extract lines, output names T<T>K_<PE|RET>_...
- `python_cryo/cryo_model.py` 1-D trap model (v3): activated hopping, multiphonon
  (Makram-Ebeid & Lannoo) trap ionization above PF, Franck-Condon trap<->electrode
  tunneling (fc_tunnel), retention-only mode, ATLAS device values.
- `python_cryo/couple_atlas.py` multiplies the ATLAS trapped charge vs time by
  F(t) = Q_full/Q_base from Python. Puts results in `python_cryo/results/`.
- `results/atlas/` ATLAS outputs that the user runs and uploads.
- `archive/python_qf_path/` earlier teammate package (Python -> equivalent qf -> ATLAS
  read). Kept for reference only; its trap density (1e19) and 4-plane grid are outdated.

## Verified facts
- ATLAS/DeckBuild keywords used in the decks were checked against the user manuals
  (stored in the private repo wndmswo0728-cyber/silvaco-manuals; do not copy them here).
- 77 K read decks converge at default precision (SONOS v1 read: VT fresh 0.7542 V,
  programmed 1.2199 V, shift equals the Python value within 2 uV).
- 4-plane v1 Python results were grid-dependent (the SONOS PGM/ERS inversion was a
  numerical artifact). Use planes >= 8 (default 16).

- 77 K convergence (diag decks in atlas/diag): SOLVE INIT failed until MODELS was moved
  before CONTACT/METHOD (manual 2.5.2 order); VD=0.1 V in one step diverged, a small VD
  ramp works. With both fixes the 77 K DYNASONOS deck reaches VD=0.1 V, VG=1 V (diag H2,
  26.9 min, -160 precision). Starting at 300 K and lowering T inside one run diverged.
  77 K decks need simflags -160: with 64-bit the read converged but the first Program
  time step failed with "NaN or Inf in SONOS tunnel current" (exp(E/kT) overflow).

- Program transient "NaN or Inf in SONOS tunnel current" (also at 300 K, diag P6) came from
  the deck changes: PF.NITRIDE with NT.P>0 needs HOLE.DEPTH (default -999 eV) -> set
  hole.depth=@Enit; and the 1 ns gate ramp needs METHOD DT.MAX=2e-11 (time step jumped to
  0.6 ns near 13 V). With both (diag P11a/P11c) the 300 K SONOS Program reaches 16 V / 10 ns
  with all added models. MODELS now sits after NITRIDECHARGE and before METHOD.

- 77 K Program ramp: with PROJ on the ramp solves the tunnel current became NaN near Vg
  2.1-2.4 V for every time step tried (P12, P13 down to 0.25 ps, P13b, P15b without
  PF.NITRIDE). Diag P14 (DT.MAX 5e-12 over the whole 1 ns ramp, ramp split at Vg/10, NO
  PROJ on the ramp) reached 16 V / 10 ns at 77 K in 2.8 h with all models. All decks use
  this ramp form (300 K too); PROJ kept for constant-bias holds.

- Retention decks: the original nit.n=1e18 + 1e19 in two SOLVE steps did not converge at
  77 K (Newton 25 iterations).
- SOLVE NIT.N OVERWRITES (measured, despite the manual's "cumulative"): 10 x 1e17 + 40 x
  2.5e17 left exactly 2.5e17 in the PGM .str (probe 2.2e17); the team original ends at 1e19
  (teammate probe 9.0e18). Decks step 1e17, 2.5e17 ... 3.75e18, then 1.25e17 steps to 1e19
  (66 solves): 2.5e17 steps stopped at 4e18 at 77 K, half steps reached 1e19 (diag R1).

- First 77 K SONOS retention run (2.2e17 only, not for the 10-year verdict): charge continuous
  through every step (SOLVE INIT SONOS keeps the trapped charge); SS 22-23 mV/dec (mesh OK);
  -18 % in 10 y via tunnel-oxide electron current; post-retention read diverged at Vg -1.09 V
  (cause unclear; see model order below); trapped electrons moved to the blocking-oxide side
  (2e18 in one row), unexplained by 77 K PF -> retention split at 1 s / 1e4 s with .str saves.
- TAU.N/TAU.P are unused when PF.NITRIDE is on: diag R2a (tau 1e-4 s, team) and R2b (tau
  removed) gave byte-identical 77 K results to 1 s. First-second loss (~8 %) = the nitride row
  next to the tunnel oxide tunnels out; interior unchanged; blocking-side pile-up comes later.
- Deck VT extract picks the global max gm (end of sweep); couple_atlas.py re-extracts VT at the
  first gm peak from the Id-Vg files. Python initial occupancy = ATLAS probe Q(0).
- P/E decks end with an ERS-state retention (team review item 4): MW = VT_PGM(t) - VT_ERS(t).
- All decks: static solves (injection, reads) without PF.NITRIDE, transients with it. The 2nd 77 K
  retention run with PF.NITRIDE in static solves was invalid (PGM channel off up to 8 V, +28 %
  charge at the retention start). Reads after pulses LOAD the .str saved at the end of the pulse.

- Both temperatures now use simflags -160: 300 K 64-bit stalled at NIT.N 6e18 (precision floor).
- "solve init"/"solve init sonos" + "solve prev" after a read RE-APPLIED the read bias (Vg 8 V,
  VD 0.1 V): the 300 K Erase ramp started at 8 V and failed. P/E decks now ramp drain and gate
  back to 0 V with DC steps before Program, Erase and the ERS retention.

- SOLVE INIT SONOS keeps the trapped charge AND the electrode biases (SOLVE INIT resets to 0 V):
  after the PGM read it re-solved at Vg 8 V / VD 0.1 V with 1e19 trapped, failed, and the 77 K
  retention transient then hit NaN. Decks now reach 0 V by DC steps (RAMP_DOWN / gate steps)
  after every read or pulse that precedes a transient or a read; SOLVE INIT SONOS only at 0 V.
- 300 K NIT.N stall is caused by PF.NITRIDE during the static injection (diag R3c without it:
  1e19 in 3 Newton iterations per step; R3b ni.min 1e-40 failed; R3d without bbt.kl/trap.tunnel
  barely passed). Diag R4 (77 K and 300 K OK): retention decks now inject and read with
  "srh + Si models" and re-specify "srh pf.nitride + Si models" only for the retention
  transient (team original order, without mos); all three reads use the same models.

- LOAD INFILE=<.str> MASTER restores the trapped nitride charge exactly (diag R5a: same netcharge
  and VT as the in-run PGM read). Reads after a retention transient now LOAD the .str just saved
  (in-run SOLVE INIT SONOS + SOLVE PREV failed at 300 K; R5b load read worked).
- bbt.kl with default D = 1 generates in equilibrium (0 V current, left Id-Vg branch, PGM hump =
  drain->substrate); VT identical without it (R6); retention Q(1e4 s) identical with bbt.hurkx (R7b,
  0.7527 vs 0.7526). Decks now use bbt.kl bbt.hurkx; SONOS runs without hurkx stay valid
  (charge and VT identical); redo only their Id-Vg leakage plots by LOAD + read with hurkx.
- 300 K SONOS retention (ATLAS-only, 8.84e18 probe): VT_init 0.534, VT_PGM 3.480, VT 10 y 2.242 V;
  Q/Q0 10 y 0.635; electrons pile up at the blocking-oxide side (1.24e19 in the top row), so VT
  falls more than Q (58 % vs 63.5 %): use the read VT, not VT linear in Q (0.16 V too high).

- Diag B1 77 K: PF.NITRIDE in a static solve changes nothing (a/b .str identical; PGM read with it
  normal, VT 4.00 V). So the 2nd 77 K run failure is NOT read-time free electrons; open candidate:
  injection with PF.NITRIDE on (compare R1 vs R4 77 K .str). Final decks inject without it.
- Diag B1 (300 K): a static solve with PF.NITRIDE diverges (NaN) from a converged 1e19 state:
  in static solves the trap occupancy is frozen but the PF emission term still feeds free electrons
  into the nitride (no steady state). Keep PF.NITRIDE out of static solves (correct, not a bypass).
- Diag B2/B3: after a transient, SOLVE INIT SONOS + SOLVE PREV leaves a stale initial guess (the
  next solve at the SAME 0 V starts with a 1e-1.4 potential update and fails); without the
  transient (B2) it works; METHOD reset does not help (B3b). save -> LOAD restarts from the saved
  solution, so reads after transients use LOAD.

- Diag B5/B6 (77 K): the injected states with/without PF.NITRIDE are identical, and so are the
  read states at Vg 0-4 V (B6). The failed reads (channel off to 8 V / stop at 4.6 V) only occur
  with PF.NITRIDE active in static solves AND a read path through -2 V: a path-dependent Newton
  problem, not physics. Keep PF.NITRIDE out of static solves. Diag B7 checks the final read path.

- Diag B7/B8 (77 K, final models, no PF.NITRIDE): the PGM read via -2 V still kept the channel off
  up to 8 V -> the B5/B6 "PF.NITRIDE" condition was wrong; the trigger is the read path through
  -2 V with 1e19 trapped at 77 K (0 V-start reads in B6 all fine; 300 K fine). All reads now start
  at 0 V: up 0 -> 8 V, then LOAD the saved Vg=0 state and go down 0 -> -2 V (_IdVg_neg.dat; merged
  by couple_atlas.py). Diag B9 (77 K, 300 K) checks it.

- Diag B9 (77 K VT 3.6959 V, 300 K 3.4795 V): 0 V-start reads work; in-run read = load read. Checks done.
- Retention transients stop at 1, 10, 100, 1e3, 1e4 s (save .str, continue with tstop) and the deck
  end LOAD-reads each (states RETt1s..RETt1e4s, ERSt1s..ERSt1e4s). couple_atlas.py: paper_fit (fit
  1 s-1e4 s with alpha - beta*ln(t+gamma), extrapolate, compare with the 3e8 s read; MW(t)), loss per
  decade after 1 s, and a Python equilibrium test (empty/PGM/ERS starts at 0 V).
- Python v4: the equilibrium test found the oxide-only FN/direct band injection charging EMPTY traps
  to +1.0 V in 10 y at 300 K (no reverse process; carrier left the oxide below the nitride band edge).
  Band injection now continues the WKB action through the Si3N4 gap (nit_mass 0.5) and is 0 without a
  turning point in the nitride. Empty starts stay at 0; PGM-start retention unchanged.

- Diag P16 (77 K Program ramp to 10 ns): DT.MAX 2e-11 on the 2nd segment = 5e-12 within 0.03 % at
  10 ns (1.49 h -> 35.7 min); -P 4 byte-identical (-> 23.5 min). P/E decks use both; Erase ramp keeps
  5e-12 (untested); retention decks unchanged.

- 300 K P/E (P16 decks): static gate steps from the end-of-Program state (16 V) failed at every step
  incl. a direct 16 -> 0 V solve (NaN in currents; frozen traps + high-field injection, no steady
  state); the read log was empty. P/E decks now end each pulse with a transient fall edge (mirrored
  rise, pf.nitride on, then 1 us at 0 V, TSTOP ... RELATIVE), save at 0 V, load, read. Not run yet.

- MY DECK BUG (2026-11-22): after the split reads every read ENDED at Vg = -2 V and RAMP_DOWN's gate
  step (vstep=-0.2 to 0 V) cannot move up from -2 V, so the 300 K retention ran 3e8 s at Vg = -2 V
  (invalid) and the P/E pulses/ERS retention started at -2 V. Each read block now LOADs its _rd0.str
  (Vg 0, VD 0.1) at the end. atlas/check_bias.py traces Vg/VD statically; make_cryo_decks.py runs it
  and stops on any problem. The FIRST 300 K retention result (VT 2.242 V at 10 y) stays valid.

- 300 K retention (0 V fixed deck): post-retention LOAD + first static solve at 0 V failed (Newton 25).
  Hypothesis: MODELS without pf.nitride does NOT switch it off after a pf.nitride transient (logicals
  are set false only with ^, manual 2.5); static PF diverges at 300 K (B1), harmless at 77 K. Explains
  B3a/b, the P/E post-Program NaN and this failure; fresh runs never with PF (B2, R5b) worked. Static
  MODELS now 'srh ^pf.nitride'. CONFIRMED by diag D1 (300 K): D1b (no ^) failed at the first static
  solve after the 1 s retention; D1a (^) read normally (VT_init 0.5348, VT_PGM 3.4799, VT 1 s 3.2018 V).
  The B2/B3 'stale initial guess' reading is superseded by this.

- Teammate package review (C, A): couple_atlas.py also extracts constant-current VT (1e-9..1e-7 A)
  -> T<T>K_<DEV>_vt_methods.csv; 300 K SONOS dVT agrees with max gm within 4 mV. Python nit_offset
  (Si->Si3N4 CB, default 2.0 eV) sensitivity 1.45-2.1 eV: retention 10 y dVT changes <= 0.19 V, F <= 0.08,
  77 K > 300 K in all cases (Python-only; Program comes from ATLAS).

- Paper pulse decks (not run): <DEV>_PAPER_{PGM,ERS}_{T}K.in from paper_decks(): wake-up +6.5/-6.5 V 500 us,
  write +6.5 V / erase -6.5 V 5 us, all transient times RELATIVE, PGM and ERS retention from real pulses
  (outputs _PP_). couple_atlas.py analyses them with prefix PP_. Python standalone P/E is weak (own PF
  with optical_k 4 empties traps at 16 V/300 K; FN capture 0.05) - not used for results; compare with the
  ATLAS pulse P/E before aligning. Earlier '~3 V in ATLAS' referred to nit.n injection, not a pulse.

- 300 K SONOS retention, FINAL deck (ATLAS-only, results/atlas/run3_300K_SONOS_RET): VT 0.5336/3.4795/
  2.2401 V (10 y); snapshots 1 s..1e4 s 3.2005/3.1943/3.1369/2.8562/2.6340 V; loss concentrated 100 s-1e4 s.
  Paper log fit on 1 s-1e4 s predicts 1.400 V at 3e8 s vs 2.240 simulated (0.84 V too pessimistic):
  report the direct 3e8 s value. cc-VT = gm-VT within 4 mV. 77 K retention failed at the t1e3s snapshot
  load (Newton 25 at 0 V); t100s read ran at VD 0.011 V (drain ramp stalled). Waiting for .str/logs.

- 77 K SONOS retention, FINAL deck (ATLAS-only, results/atlas/run3_77K_SONOS_RET): valid reads init/PGM/10 y
  VT 0.7503/3.6959/1.8422 V (deck Vt_RET 7.17 is a wrong global-gm pick). Snapshot reads 1/10/100 s: channel
  never on (invalid), t100s drain stalled at 0.011 V, t1e3s load + solve prev failed (Newton 25). Q/Q0 equals
  300 K to 1e3 s, then 77 K loses MORE (3e8 s 0.453 vs 0.634). .str: top nitride row (blocking side) fills to
  3.3e19, free electrons ~3e2 cm^-3 in the nitride CB during the transient at both T (not thermal). Suspect
  free-electron drift; diag E3b (nitride mun 0.01, 77 K to 1e4 s), E2a/b/c (snapshot reads, with SOLVE INIT
  SONOS after LOAD) in the 77 K retention folder. Do not tune toward the expected result.

- 77 K ERS stall (V2 decks, atlas/V2_sonos/77/test_mesh, fresh device ramp 0 -> -12 V in 1 ns): stalls at -8.07 V (A),
  -8.85 V without hole traps (H1, p converges, n does not), -8.2 V with S/D 50 nm outside the gate (H2), -8.2 V with bottom-oxide mv=10 (H3, hole tunneling
  mass; manual: MC/MV are the tunnel-oxide masses) -> not hole traps, not the gate-edge n+ overlap, not hole tunneling. Failing pattern: n x-norm stuck at -0.301 (n can only halve per Newton iteration) and
  n/p rhs nearly equal. PGM-state .str at -6.6 V (77 K): free n 1e2..1e10 and p 1e9..1e12 cm^-3 in the nitride bands,
  n piled at the tunnel-oxide side (oxide n 60+ orders lower; 1 eV CB offset blocks thermionic escape at 77 K).
  TEST_S_save_{77,300}K.in save the fresh-device state at -6.0/-7.2/-7.8/-8.04 V with SONOS.RATES/RECOMB to locate it.
- TEST_S result (fresh device, same Vg, 77 vs 300 K): gate-side (blocking oxide) SONOS rates identical at both T (gate
  injection is fine). At 77 K only, the tunnel-oxide side shows free n/p 1e9..1e12 in the nitride, trapped n/p ~1e13..1e15,
  trap rates 1e23..1e25 (300 K: free carriers <1e-9, rates <1e3); minority electrons in p-Si median 1e7..1e8 at 77 K
  (equilibrium ~1e-57) vs 1e2.9 at 300 K (= equilibrium). Reading: unresolved minority carriers below the CLIM.DD cut-off
  (manual: solutions below it are not required to converge, "false solution") feed DYNASONOS Si<->nitride exchange.
  clim.dd=4.5e13 was MY addition (commit 0d2a22d, = Si default); original V2 had none and also stalled (-7.1 V, PGM state).
  TEST_T1 (clim.dd 1e8) / TEST_T2 (5e-17 = 300 K default ratio to ni) test this; they also save the 0 V initial state.
- TEST_T1/T2 result: lowering clim.dd makes the 77 K ramp unusable. After 3.1 h T1 (1e8) was at Vg -0.07 V (dt 1.6e-14 s),
  T2 (5e-17) at -1.03 V (dt 2.3e-15 s); n rhs floors at 1e-14..1e-15 (criterion 5e-18), n x-norm up to +2.9. The default
  cut-off cannot be lowered at 77 K; the init0V .str files (static 0 V) are still to be checked for minority n.
- Why the 77 K exchange is non-physical (TEST_S77 -6 V .str band edges; code 114 = Ec, 113 = Ev, eV): nitride hole-trap level
  (Ev_nit + 1.2) lies inside the Si gap (manual: tunneling that starts/ends in the channel gap is zero); nitride Ev is 1.05 eV
  below Si Ev, so hole injection ~exp(-1.05/kT) = 1e-18 (300 K) vs 1e-69 (77 K); ATLAS gives the reverse (1e-5 vs 1e23).
  Exact internal term not identifiable from outputs. Workaround in progress: temperature scan with the PF split decks
  (atlas/V2_sonos/tscan/<T>/, only `set temp` differs: 200/150/120/100 K) to find the lowest T where ERS converges and the
  VT_ERS(T) trend; report 77 K ERS as extrapolated if flat.
- SONOS.RATES codes (TEST_S): 833 = free-hole capture (matches sigmat.p*vth*p*(NT.P-pt) within x3 at 77 and 300 K);
  830/832 = tunneling generation terms. Gate side 830/832 identical at both T; tunnel-oxide side 77 K 1e22.7/1e22.8 vs
  300 K 1e1.4/1e-4.5 (-6 V). The documented equations (3-586/3-589) with the .str band edges give ~0 there, so the deviation
  is in undocumented internals (Fermi factor s, equilibrium emission e_eq, sub-cut-off carrier handling).
- tscan run 1: PGM_PF finished at 300/120/100 K (ERS running). 150 K and 200 K PGM_PF stalled right after the ramp
  (16 V hold, t ~1.03-1.06 ns, dt 3e-13/4e-14 s): n x-norm floor -3.6..-4.0 vs criterion -4 (cx.tol 1e-4), rhs n ~1e-12.
  Fallback decks <T>K_tol5e-4.in change only cx.tol 1e-4 -> 5e-4 on PGM_PF lines 129/132/134 (hold + PGM read).
- tscan run 1 ERS: 300 K ERS_PF finished. 100 K and 120 K ERS_PF show the 77 K stall pattern (n x-norm -0.301 halving,
  n/p rhs equal) from about -7.2 V (100 K, ~0.01 V/min at 42 min) and -7.8 V (120 K, ~0.003 V/min). Stall onset vs T
  (PGM state, ERS_PF): 77 K -7.1..-7.2 V, 100 K -7.2 V, 120 K -7.8 V, 300 K none. If they crawl through, check the
  .str for spurious tunnel-oxide-side trapping before using VT_ERS.
- tscan 300 K result (results/atlas/tscan_300K_SONOS_PF, ATLAS-only, verified): VT init/PGM/ERS 0.6073/3.4290/1.6770 V
  (gm), MW 1.752 V; netcharge -8.357e-15 -> -3.208e-15 C/um (61.6 % removed). Erase = trap-to-channel tunneling from the
  rows next to the tunnel oxide (interior rows unchanged, holes small): physically T-independent, which supports
  extrapolating VT_ERS(T). Older no-PF V2 300 K deck gave PGM 3.509 / ERS 1.395 V (tau.n 1e-4 s emission).
- tscan run 2: ERS_PF stalls with the 77 K pattern at 100, 120, 150 and 200 K (user report); only 300 K completes, so no
  VT_ERS(T) trend. Fallback (ASSUMPTION, label it): 77 K ERS state = 300 K erase charge read at 77 K. tscan/300noTE/
  SONOS_ERS_300K_noTE.in = 300 K ERS_PF with tau.n/tau.p removed and ^pf.nitride in the transient (no thermal emission;
  bounds the thermal part that is absent at 77 K). tscan/cool77/SONOS_COOL77_from300K.in loads ../300 PGM0V, ../300 ERS and
  ../300noTE NOTE_ERS at temperature=77, solve init, and runs the PGM_PF/ERS_PF reads (COOL77_*.log). Not run yet.
- V2 TEMPERATURE NOT FULLY APPLIED (strong evidence, results/atlas/tscan_native_reads): every V2 read has SS 91-94
  mV/dec from 300 K down to 77 K (physics ~22-26 at 77 K; make_cryo 77 K retention deck 25.9) and VT_init FALLS on
  cooling (0.607 -> 0.484 V; retention deck +0.22 V), while mobility (Id) does follow T. V2 decks put MODELS ...
  temperature= after CONTACT/NITRIDECHARGE/METHOD; manual 2.5.2 order is MATERIAL -> MODELS -> CONTACT -> METHOD.
  Cooled 300 K states read at 77 K behave like the native V2 77 K reads (same -0.124 V shift; MW 1.752 V = 300 K).
  PGM charge falls with T in V2 (-8.36 -> -5.32e-15 C/um, 300 -> 77 K). All V2 77 K numbers are suspect until
  TEST_O1 (read, 77/300 K) and TEST_O2 (77 K fresh erase ramp) with MODELS moved before CONTACT are checked.
- 300 K erase without thermal emission (results/atlas/tscan_300K_SONOS_noTE, ATLAS-only, verified): VT_ERS 1.6896 vs
  1.6770 V with PF (12.6 mV), charge removed 61.14 vs 61.61 %; electron profiles identical, difference = holes trapped
  only with PF on. The 300 K erase is tunneling; thermal emission bound for a 77 K ERS assumption: ~13 mV.
- Order-fixed cool77 (MODELS before CONTACT): load 300 K PGM0V + plain SOLVE INIT at 77 K -> first Newton solve diverged
  (n/p x-norm +3..+10, psi capped, "Cannot trap"), unlike the V2-order run: with the fix the run is really at 77 K and
  needs SOLVE INIT SONOS (manual: prevents large carrier concentrations in a charged nitride at SOLVE INIT). v2 deck:
  load -> [solve init (ERS files were saved at -12 V)] -> solve init sonos -> solve prev; outputs COOL77s_*.
- CONFIRMED (TEST_O1, 2026-11-28): with MODELS ... temperature= before CONTACT/METHOD the 77 K fresh read gives SS 22.1
  mV/dec, VT_cc 0.701 V (V2 order: 93.2 mV/dec, 0.217 V); 300 K is unchanged (0.432 vs 0.435 V, 90.6 vs 90.8). So every
  V2-order result below 300 K (77 K PGM/ERS, the ERS stall, tscan 100-200 K, the first cool77) was a mixed 77/300 K
  calculation and is invalid; 300 K V2 results stay valid. 77 K decks must insert the MODELS line before CONTACT.
- cool77 v2 (order fixed): PGM300 block (load PGM0V -> solve init sonos -> solve prev -> read to 8 V) WORKED at true 77 K
  (Id(8 V) 6.9e-3 A). ERS300 block (load ERS saved at -12 V -> plain solve init -> solve init sonos -> solve prev) diverged
  in solve prev (n x-norm +3..+6): plain SOLVE INIT at 77 K with a charged nitride poisons the guess. v3: SONOS_ERS0V_make
  _300K.in brings both 300 K ERS states to 0 V with SOLVE INIT at 300 K (as PGM_PF does for PGM0V); SONOS_COOL77_ERS
  _order_v3.in loads them at 77 K with solve init sonos only and reads 0 -> 7 V (no -2 V excursion).

- TEST_O2 (order fixed, fresh 77 K Erase ramp) reached -12 V at 1 ns with no stall (results/atlas/order_fix_77K): the 77 K ERS
  stall was the V2 MODELS order. cool77 v3: PGM300 read at true 77 K VT_gm 3.706 / VT_cc 3.516 V, SS 22.4 (300 K 3.429 V gm). ERS reads
  with the drain ramp at Vg = 0 failed (PF: stop at 0.63 V; noTE: false 2.6 mA state at Vg = 0). Charged states loaded at 77 K show a
  1e-13 A zero-bias S/D current (fresh 1e-35 A). v4 uses the PGM300 order (gate 0 -> 1 V, drain ramp at 1 V, read 1 -> 7 V). tscan/77fix:
  300 K PGM_PF/ERS_PF + MODELS before CONTACT, O1 fresh read, solve prev after solve init, transient fall edges (make_cryo form) instead
  of SOLVE INIT after the pulses, LOAD + solve prev reads in the v4 order, Erase times RELATIVE. Not run yet.
- cool77 v4 ERS reads also invalid (PF: channel never on to 7 V; noTE: gate ramp stopped at 0.59 V, jump 3e-13 -> 1.3e-6 A in
  58 mV, below the 77 K SS limit 15.3 mV/dec). Static 77 K reads of charged states are path-dependent (only PGM300 worked).
  Superposition check: dVT_PGM (cc 1e-7 A) 2.8222 V at 300 K vs 2.8150 V at 77 K -> derived VT_ERS(77 K) 1.767 V (PF) / 1.782 V
  (noTE), MW 1.749 V vs 1.757 V at 300 K (derived, not a read). New: transient reads (drain 10 ns, gate 10 V/us, dt.max 1 ns,
  Id = (I_d - I_s)/2 removes displacement current; tscan/tread_vt.py): cool77/SONOS_COOL77_TREAD_check.in (fresh + PGM300,
  must match static 0.701 / 3.516 V), _TREAD_ERS.in, 77fix/SONOS_READ_77K_fix_tread.in. Not run yet.
- gm CHECK (max gm equal for all states at one T): 300 K V2 2.44e-5 A/V for fresh/PGM/ERS, make_cryo 77 K init/PGM 5.3e-5;
  the static V2 77 K PGM300 read has 2.03e-3 vs fresh 1.92e-4 A/V (10.5x) -> NOT valid (its VT 3.706/3.516 V withdrawn).
  Superposition holds with valid reads (make_cryo dVT_PGM 2.9459 V at 300 K vs 2.9456 V at 77 K). Transient reads: cool77
  TREAD_check/_ERS stalled after the transient drain ramp (t 1.003e-8 s, Vg 0, dt ~1e-14 s, 5.4 h); the 77fix read (77 K-native
  PGM state, load -> solve prev) passed it and sweeps normally (gm ~1.9e-4 A/V). cool77/SONOS_COOL77_TREAD_fresh2.in: static O1
  drain ramp + transient gate sweep on the fresh device (validation vs TEST_O1). Not run yet.
- 77fix RESULT (ATLAS-only, results/atlas/77fix_SONOS): 77 K Program/Erase at 77 K with the 300 K pulses ran (1.52 h / 1.86 h, no Newton
  failures in the transients). PGM charge -4.971e-15 C/um (300 K -8.357e-15; injection ~6x lower at the start, still rising at 100 us,
  spread over the nitride instead of filling the tunnel-side rows). VT fresh/PGM 0.780/2.400 V gm (cc 0.702/2.320) vs 300 K
  0.607/3.429. Transient read = static read (5.5 mV gm) and gm 1.925e-4 = fresh -> verified. ERS charge -3.155e-15 (36.5 % removed;
  300 K 61.6 %). ERS transient read running; static ERS read failed. In one run, a relative TSTOP after LOAD seems to use the previous
  block's end time (ERS block holds Vg 0 to 6.4e-7 s): put each transient read in its own deck or check the time column.
- TRANSIENT READ VERIFIED (fresh2, 77 K fresh device): VT_gm 0.7802 V = static O1 0.7802, VT_cc(1e-7 A) 0.7009 vs 0.7014, gm equal,
  Id equal within 0.1 % above 1e-7 A; below ~1e-9 A a ~3e-10 A displacement floor (use gm and cc 1e-8/1e-7 A; tread_vt.py takes SS
  from 1e-8..1e-6 A for transient logs). So the 77fix PGM read (2.400 V gm) is valid; the ERS transient read will be too.
- 77 K MW (ATLAS-only, verified, results/atlas/77fix_SONOS): VT_ERS 1.7833 V gm / 1.7040 cc (transient read, gm 1.924e-4, disturb
  -0.05 %); MW 0.617 V (gm) / 0.616 V (cc) at 77 K vs 1.752 / 1.757 V at 300 K with the same +16 V 100 us / -12 V 500 us pulses.
  dVT_ERS 1.003 vs 1.070 V, dVT_PGM 1.620 vs 2.822 V: the 77 K MW loss is the weaker Program. Relative-time carry-over confirmed
  (ERS gate sweep began at 6.4e-7 s).
- tscan/300fix: the three 77fix decks with only `set temp=300` changed (diff = line 27), so the 300 K/77 K MW comparison uses
  identical procedures (fall edges, reads). 300 K V2 results stay valid (O1: order has no effect at 300 K); 300fix checks the
  procedure difference (expected MW ~1.75 V). Run order PGM -> ERS -> READ in one folder. Not run yet.
- Deck cleanup (all runs will be redone): ERS decks without the -6.6 V ramp split/saves and without clim.dd (single 1 ns ramp,
  dt.max 5e-12, relative); the read deck split into SONOS_READ_PGM_/SONOS_READ_ERS_<T>K_fix.in (one read per run: no relative-time
  carry-over); 300fix regenerated (only set temp differs). Full line-by-line comparison with the original deck and the reason for
  every change: atlas/V2_sonos/tscan/CHANGES_KO.md. Not run yet.
- ONE DECK PER TEMPERATURE: tscan/77fix/SONOS_PE_77K.in and tscan/300fix/SONOS_PE_300K.in (only line 29 set temp differs):
  fresh read -> Program -> TREAD_PGM -> Erase (from the saved PGM state) -> TREAD_ERS. Static PGM/ERS reads dropped; after each
  LOAD absolute times (time restarts at 0 after LOAD; RELATIVE right after LOAD used the previous transient's end); RELATIVE only
  for fall edges; reads with cx.tol=1e-5 (default, as validated). File names end with _temp_$temp| (e.g. ..._cwf_4.05|_temp_77|.log).
  CHANGES_KO.md lists every change vs the original and why. Not run.
- V3 LAYOUT (user server and repo): atlas/V3/SONOS/77/SONOS_PE_77K.in, atlas/V3/SONOS/300/SONOS_PE_300K.in (-P 6, file names end
  with _temp_$temp|), change list atlas/V3/SONOS/CHANGES_KO.md. These replace tscan/77fix and tscan/300fix. Not run yet.
- atlas/V3/check_deck.py (static deck check: variables, MODELS order, save/load names, pf.nitride on/off per solve, METHOD values,
  bias and time trace incl. the RELATIVE-after-LOAD trap): SONOS_PE_77K/300K 0 problems; all 22 transient segments identical to the
  77fix decks that ran (Erase split merged; read drain hold 2e-8 s); non-comment diffs only -P 6, _temp_ names, clim.dd. Run times
  (77 K, -P 4): fresh read 0.07 h, Program 1.06 h, Erase 1.69 h, transient reads ~2.0 h (PGM) + ~1.6 h (ERS) -> ~6.4 h total.
- TANOS V3 (not run): atlas/V3/TANOS/{77,300}/TANOS_PE_<T>K.in = V3 SONOS deck + the team TANOS.in differences (cwf 4.5, gate
  material TaN without n+ doping, Al2O3 blocking, Sio2 tunnel, material lines renamed, erase itlimit=50, TANOS_/toxide_Al2O3 names);
  reads widened to the team ranges (PGM 0->8 V, ERS 0->7 V plus a last 0->-2 V branch TREAD_ERSneg, separate LOAD). check_deck 0
  problems. atlas/V3/TANOS/CHANGES_TANOS_KO.md.
- V3 output names = team names: read logs are <DEV>_PGM_*.log / <DEV>_ERS_*.log again (were TREAD_*), TANOS extra <DEV>_ERSneg_*.log;
  only addition vs the team names is _temp_$temp|. Read logs are transient logs (14 columns, time first, one row per time step).
- 300 K V3 vs original (results/atlas/V3_300K_SONOS_check, verified): V3 Program/Erase charge = original (-8.3563 vs -8.3566e-15,
  -3.2081e-15); currents identical above ~1e-8 A; below, the 10 V/us transient read logs the gate charging current (about -1e-9 A),
  so the team's 1e-9 A CCM VT cannot be read. User requirement: same read method at both T and graphs like the original static
  reads; team CCM current 1e-9 A. TEST NITREAD (atlas/V3/SONOS/test_nitread, not run): copy the saved Program/Erase trapped charge
  row by row (15 rows x 3 x-boxes, 4 passes) with SOLVE NIT.N/NIT.P into a fresh device and read statically (0 V start, small drain
  steps, negative branch from the saved 0 V state). 300 K must match the original reads (1e-9 A VT 3.0679 / 1.3146 V); 77 K ERS
  tests whether the static read then works. This is a workaround, not the team's method (the team reads the transient state directly).
- TEST NITREAD 77 K ERS (results/atlas/nitread_77K_ERS, ATLAS-only; INVALID, see parser bug below): static read of the NIT.N-rebuilt 77fix ERS state
  completed -2 -> 7 V, max gm 1.925e-4 (= fresh), VT_gm 1.829 V, VT_cc 1e-9/1e-7 A 1.704/1.763 V; netcharge -3.352e-15 vs -3.155e-15 of
  the real state (+6.3 %), so VT is 46 mV (gm) / 59 mV (1e-7 A) above the transient read of the real state (cause not identified).
  300 K NITREAD not run.
- Manual p.318 (DYNASONOS): in steady state the trapped charge stays fixed (VT shift calculations); with the gate stack as wide-gap
  semiconductors SOLVE INIT may add spurious compensating free carriers -> "revert the gate stack materials to insulators" or SOLVE
  INIT SONOS. p.1629: NIT.N works with or without the SONOS models. TEST B (not run): atlas/V3/SONOS/77/TEST_Ba_ERS_77K.in (LOAD the
  V3 77 K ERS .str, then MATERIAL ... INSULATOR on the 3 stack materials) and TEST_Bb (insulator in the header, then LOAD); static
  read 0 -> 2.5 V. Pass: no error, reaches 2.5 V, Id(1.8 V) ~1e-6..6e-6 A (fresh 1.95e-4 A), max gm ~1.9e-4 A/V.
- TEST B RESULT (results/atlas/V3_77K_SONOS_Btest, ATLAS-only, verified): static read of the real 77 K ERS state (V3 .str) works.
  Ba and Bb both 0 -> 2.5 V, byte-identical: netcharge -3.15475e-15 (= state), max gm 1.922e-4 (= fresh), VT_gm 1.7837 V (transient
  read 1.7835), VT_cc 1e-9/1e-8/1e-7 A 1.6588/1.6813/1.7088 V, SS 22.5 mV/dec. Bb .str: stack carrier fields (106, 111) are 0
  (insulator); Ba .str keeps the loaded values (class change after LOAD may not apply). Path also differs from the failed 77fix read
  (drain ramp at Vg 0 first). Use the Bb form (separate read run with the stack as insulators in the header). Full-range reads
  (incl. -2 V) and the 300 K check against the original static reads are not run yet.
- MY PARSER BUG (make_nitread_test.py read_str): .str 'c' lines are 1-based, 'n' lines 0-based; read_str paired n k with c k, so
  every node got the coordinates of the node above it (nitride appeared at y -0.0108..-0.00329 instead of -0.010..-0.003). Row
  order and values were right, coordinates one node off. The NIT.N boxes were therefore one row toward the gate (tunnel-side row
  left empty): TEST NITREAD 300 K PGM netcharge -1.0139e-14 vs -8.357e-15, VT(1e-9 A) ~3.63 vs 3.068 V; 77 K ERS +6.3 %. Both
  NITREAD results are INVALID (not a test of the method). Script not fixed (not requested); correct pairing is n k <-> c k+1.
- FULL STATIC READ DECKS (not run): atlas/V3/SONOS/{300,77}/SONOS_READ_<T>K.in from atlas/V3/SONOS/make_read_decks.py (only set temp
  differs). Header = SONOS_PE_<T>K.in with the 3 stack MATERIAL lines semiconductor -> insulator (TEST Bb form); LOADs the initial/PGM/ERS
  .str saved by SONOS_PE_<T>K.in (all saved at Vg 0, VD 0) and reads the ORIGINAL ranges (initial -1 -> 6, PGM 1 -> 8, ERS -2 -> 7 V);
  drain to 0.1 V in small steps at Vg 0 first, then the gate to the start voltage (not logged). Logs STATIC_SONOS_{initial,PGM,ERS}_
  ..._temp_<T>|.log. check_deck: only the expected external-LOAD flags (it does not know the bias of external files). Pass: 300 K =
  original static reads (1e-9 A VT initial/PGM/ERS 0.2455/3.0679/1.3146 V, gm 0.6073/3.4290/1.6770 V, max gm 2.445e-5, netcharge
  -8.3566e-15 / -3.2081e-15); 77 K all three sweeps complete, max gm ~1.92e-4, ERS VT_gm ~1.7837 V (TEST B), PGM ~2.40 V (77fix).
- 77 K STATIC READS (results/atlas/V3_77K_SONOS_static, ATLAS-only, verified): SONOS_READ_77K.in completed all three original ranges
  (initial -1 -> 6, PGM 1 -> 8, ERS -2 -> 7 V). VT 1e-9 A 0.6557/2.2745/1.6588 V, VT_gm 0.7803/2.4001/1.7837 V, max gm 1.921/1.923/
  1.922e-4, SS 22.2-22.7, netcharge 0/-4.97106e-15/-3.15475e-15 unchanged; VT_gm = transient reads within 0.3 mV. MW 77 K 0.6157 V
  (1e-9 A) / 0.6164 V (gm) vs 300 K original 1.7533 / 1.7520 V. The -2 V excursion works with the insulator stack. 300 K run pending;
  the V3 300 K ERS .str (uploaded) equals the tscan/300 ERS state (nt integral ratio 1.000001).
- 300 K STATIC READS (results/atlas/V3_300K_SONOS_static, ATLAS-only, verified): SONOS_READ_300K.in reproduces the team original reads:
  same Vg points, Id within 0.57 % at every point (subthreshold included), VT 1e-9 A 0.2458/3.0681/1.3148 V vs 0.2455/3.0679/1.3146,
  gm VT within 0.2 mV, netcharge equal. MW 1e-9 A 1.7533 V (300 K) vs 0.6157 V (77 K); dVT_PGM 2.8223 vs 1.6188 V, dVT_ERS 1.0690 vs
  1.0031 V. SONOS read problem solved: same deck at both T (only set temp), original graph form, 1e-9 A CCM usable.
- V4 DECKS (not run; user will rerun SONOS from scratch): atlas/V4/<DEV>/<T>/<DEV>_<T>K.in for SONOS, TANOS, TANS from
  atlas/V4/make_v4_decks.py. ONE ATLAS run per deck (user: do not split into two runs; one read method): V3 SONOS_PE lines 1-112,
  125-160, 173-208 (reads removed) with the team TANOS/TANS differences (TaN 4.5 eV, Al2O3, Sio2, gate doping off, erase itlimit=50,
  TANS Tbox 0.001), then the same read for initial/PGM/ERS: LOAD, MATERIAL ... INSULATOR on the 3 stack materials (TEST Ba form),
  solve prev, small drain steps, team ranges (TANS PGM 4 -> 11 V). Logs = team names + _temp_<T>|. check_deck (resets state at GO):
  0 problems for all six. Untested: in-run reads right after Program/Erase in this form, full ranges with the in-run switch,
  TANOS/TANS at all. Change list atlas/V4/CHANGES_V4_KO.md. Team TANS.in in the repo = 1 nm tunnel oxide (Tbox 0.001); manual:
  DYNASONOS tunneling uses the Nitride-Tunneling Insulator interface and Eq. 3-589 WKB through the oxide (Channel/Oxide and
  Nitride/Oxide interfaces), so a 0 nm tunnel layer has no tunneling path in the model (no explicit "0 nm not allowed" sentence).
- TEST C1/C2 (not run): atlas/V3/SONOS/77/TEST_C{1,2}_ERS_77K.in, separate runs that LOAD the V3 77 K ERS .str and read -2 -> 7 V with
  the V4 read block; C1 without, C2 with the 3 "material ... insulator" lines (only difference). Question: is the in-run insulator switch
  needed? Limits: both are fresh runs (LOAD only); the failed 77fix ERS read was in the same run right after the Erase transient and
  gate-first, so C1/C2 do not test the V4 in-run condition (only the V4 run itself does). Drain-first alone failed before for cooled
  300 K ERS states (cool77 v3, with SOLVE INIT SONOS). Reference: STATIC_SONOS_ERS_temp_77 (VT 1e-9 A 1.6588 V, gm 1.922e-4,
  netcharge -3.15475e-15).
- TEST C1/C2 RESULT (results/atlas/V3_77K_SONOS_Ctest, ATLAS-only, verified): C1 (no switch) completed -2 -> 7 V on a false solution,
  channel never on (max |Id| 9.9e-25 A, gm 1e-28). C2 (switch) = STATIC_SONOS_ERS_temp_77 at every point above 1e-20 A (VT 1e-9 A
  1.6588 V, gm 1.922e-4, netcharge unchanged). So the insulator switch is REQUIRED and it takes effect after LOAD in a
  semiconductor-header run; drain-first alone does not fix the 77 K static read. Still untested: in-run read right after the
  Program/Erase transients (V4 form) - the V4 run tests it.
- V4 RESULT (results/atlas/V4_README.md, ATLAS-only): SONOS/TANOS 300/77 K all finished (1.59/2.77/1.83/3.08 h). P/E states = V3
  (verified). V4 IN-RUN READS ARE WRONG for charged states: rigid shift vs the V3 static reads with identical netcharge and gm (SONOS
  300 K PGM +400 mV, ERS +1.8; 77 K PGM +184, ERS +10.4; initial 0). Cause: trapped charge of both nitride interface rows (N.I double
  points) counted twice when a state is LOADed after the stack was switched to insulator in a semiconductor-header run (prediction
  1.8/384/10.8/176 mV vs observed 1.8/400/10.4/184). C2 (LOAD before the switch) and insulator-header runs (V3 SONOS_READ) are fine.
  Correct SONOS values = V3 static reads. TANOS V4 read VTs contain the artifact (est. 300 K PGM +0.22 V, 77 K PGM +0.51 V, ERS +0.07 V);
  re-read the saved .str. Fix options: separate read run with insulator header (verified) or toggle back to semiconductor before each
  LOAD (untested).
- V4 physics self-check (results/atlas/V4_README.md): dVT from each state's own saved charge (1-D) matches the verified SONOS reads
  within 2 mV; V4 PGM reads exceed it by 0.18-0.52 V (TANOS 77 K ERS +70 mV). Derived TANOS VT 1e-9 A: 300 K 0.496/4.518/0.463 V
  (MW 4.05), 77 K 0.852/6.293/0.923 V (MW 5.37). Injection 3.5-6x slower at 77 K in both devices; TANOS 300 K saturates (~10 us)
  while 77 K keeps rising; SONOS 300 K not saturated. Open: TANOS 77 K PGM/ERS SS 25.5/30.8 vs 20.7 mV/dec.
- V4 .str analysis (results/atlas/V4_README.md, V4_bands_trapped.png): .str codes 114/113 Ec/Ev, 100 psi, 106/107 n/p, 169/168 nt/pt,
  108/211/210 |J|/|Jn|/|Jp|, 103 |E|, 513 region. Bands and trapped profiles consistent with the charges; Si-surface |J| in PGM states
  (2e-3..9 A/cm2) is numerical residue (1e-12..3e-10 of q p mu E), not a current. TANOS blocking row 1.5e18 (300 K) vs 4.7e19 (77 K).
- TANOS 77 K window > 300 K (results/atlas/V4_README.md): Program charge -3.32e-14 vs -2.23e-14. At 300 K TANOS the stored charge saturates
  from ~1-10 us while S/D current stays ~-2.6e-9 A/um (charge-balance imbalance ~3e-9 A/um, S/D integral 16x the stored charge;
  77 K 1.3x): electrons pass through the stack at 300 K. Candidate: field-enhanced PF emission (TANOS nitride ~8 MV/cm at +16 V:
  ~1e6 /s at 300 K, ~0 at 77 K), then loss to the gate side. Al2O3 in the decks has eps 9.3 but SiO2 band values (Eg 9.0, chi 0.9).
  Open: injection 3.5-6x slower at 77 K from the first ns in both devices (why SONOS window shrinks at 77 K).
- V4 full re-analysis (results/atlas/V4_README.md, V4_kinetics.png): .str parsing verified (integral = probe, 4 digits). SONOS 300 K ERS has
  more electrons than PGM only in the 4 blocking-side rows (0.4 % of ERS electrons, gate injection during -12 V erase; absent at 77 K).
  Totals e cm^-2 PGM/ERS: SONOS 300 5.08e12/1.96e12, 77 3.02e12/1.91e12; TANOS 300 1.36e13/2.0e10 (+1.3e11 holes), 77 2.02e13/4.2e11.
  Centroid from the tunnel interface: SONOS PGM 0.59 nm (300) vs 1.39 nm (77) -> 77 K erase weaker (37 vs 62 % removed).

## Rules for this project
- Keep the original 300 K decks unchanged; derive everything through make_cryo_decks.py.
- Do not tune models toward the expected conclusion; add mechanisms to both
  temperatures and report sensitivity ranges for uncalibrated parameters.
- Mark every result as Python-only, ATLAS-only or coupled, and as verified or not run.
- DIAG_INJ (not run): atlas/V4/DIAG_INJ/SONOS/{300,77}/DIAG_INJ_SONOS_<T>K.in from atlas/V4/DIAG_INJ/make_diag_inj.py = V4 SONOS deck up to
  the Program transient, stopped at 10 ns, + LOG SONOS.CURR (tunneling insulator / blocking insulator current, A/m) + OUTPUT SONOS.RATES
  with .str at 1 ns and 10 ns (Vg +16 V); initial save dropped; only set temp differs; check_deck 0 problems. Question: why the 77 K
  injection is 3.5-6x slower from the first ns. Its netcharge(t) must equal the V4 TRNS_PGM log up to 10 ns.
- TANOS 77 K SS correction: the V4_README "PGM/ERS SS 25.5/30.8 mV/dec" was the slope of the 0.1 V step that crosses 1e-9 A (includes the
  knee); below it all three TANOS 77 K reads have 20.0 mV/dec (initial 19.9-20.7). The V4 read artifact is a pure shift (SS, gm unchanged).
- Al2O3/SiO2 band values: the deck MATERIAL lines set no EG300/AFFINITY; .str shows Al2O3 Eg 9.000, chi 0.900 = SiO2 at 300 K (77 K: SiO2
  Eg 9.035, Al2O3 9.000); only the permittivity (ATLAS default 9.3 for the name Al2O3) differs. Manual B.2.2: an insulator treated as a
  semiconductor needs all semiconductor parameters (EG300, AFFINITY, ...) on MATERIAL. Team decision, not changed.
- BTEST (not run): atlas/V4/BTEST/SONOS/{300,77}/BTEST_SONOS_<T>K.in from atlas/V4/BTEST/make_btest.py = V4 SONOS header + the three V4
  read blocks with the three header "material ... semiconductor" lines inserted before every LOAD (B form); logs BTEST_SONOS_*; no
  Program/Erase, LOADs the V4 .str, so it runs in the V4 SONOS <T> folder. check_deck: only the expected external-LOAD flags. Pass = V3
  static reads (1e-9 A 300 K 0.2458/3.0681/1.3148, 77 K 0.6557/2.2745/1.6588 V). Not covered: reads right after the P/E transients in-run.
- Hur et al. 2023 PDF (user upload) checked: experimental SONS FinFET = n+ poly-Si 100 nm / TEOS SiO2 2 nm / Si3N4 3.5 nm / Si (SOI fin);
  no cell TCAD, no Al2O3, no band or PF parameters. Program (4.5-6.5 V, 0.2-5 us): "MW at 77 K is comparable to that at RT" (Fig 4/6,
  ~0.25 V at 6.5 V/1 us, ~0.4 V at 5 us); Fig 8a SONOS ref [9]: PGM 16 V 100 us, ERS 16 V 400 us. Al2O3 band values must come from other
  papers (TANOS modeling: Padovani/Vandelli/Larcher JAP 110 014505 2011, IEEE TED 2011 doi 10.1109/TED.2011.2159722); their open hosts
  are blocked in this session (user declined the environment change) -> user uploads PDFs.
- DIAG_PF (not run): atlas/V4/DIAG_PF/TANOS/300/DIAG_PF_TANOS_300K_{PFon,PFoff}.in from atlas/V4/DIAG_PF/make_diag_pf.py = V4 TANOS 300 K
  deck up to the end of the 100 us Program hold (same pulse/METHOD/time grid), + LOG SONOS.CURR + OUTPUT SONOS.RATES, .str at 1 us and
  100 us (Vg 16 V). PFoff differs only by ^pf.nitride on the Program MODELS line and tau.n/tau.p removed (manual default TAU.N 1e300 s =
  no emission). Question: is the 300 K TANOS Program saturation PF emission? PFon netcharge(t) must equal the V4 TRNS_PGM log.
  Team decides the Al2O3 band values later (user, 2026-11-29).
- BTEST RESULT (results/atlas/V4_BTEST, ATLAS-only, verified): B form FAILS. Reads = V4 in-run reads (Id within 2.2e-4 at 300 K,
  identical at 77 K): PGM 3.4685 / 2.4588 V, ERS 1.3165 / 1.6691 V (1e-9 A, 300/77 K) vs correct V3 static 3.0681 / 2.2745, 1.3148 /
  1.6588. In a semiconductor-header run only the first LOAD + insulator switch is correct; later LOADs of charged states get the shift
  even when the stack is switched back to semiconductor first (the "LOAD into an insulator stack" explanation was incomplete).
  Verified read = insulator-header run (V3 SONOS_READ, 3 LOADs). A single ATLAS run with correct reads of all three states is not
  available with the tested forms; options: second `go atlas` in the same .in (insulator header) or a separate read deck.
- DIAG_INJ RESULT (results/atlas/V4_DIAG_INJ, ATLAS-only, verified): channel->nitride electron current (SONOS.CURR 2279) 8.27e-10 (300 K)
  vs 1.377e-10 (77 K) from 1 to 10 ns (6.0x); its integral = -netcharge (4 digits), blocking/hole currents negligible -> the 77 K deficit
  is the injection current. 1 ns .str: tunnel-oxide field equal (1.094e7 vs 1.097e7 V/cm), Si surface Ec-Ef -0.1008 vs -0.0455 eV
  (Boltzmann: kT ln(n/Nc)). Manual Eq. 3-564 (Tsu-Esaki) with the .str band edges gives the ratio 6.10 (ATLAS 6.01). Cause: V4/V3/team
  decks have no FERMIDIRAC (make_cryo decks had "models region=6 fermidirac incomplete ioniz cvt ..."), so the degenerate inversion
  electrons are treated as a Boltzmann gas whose energy spread scales with kT. Fix candidate (not run): FERMIDIRAC on silicon, both T.
- DIAG_PF RESULT (results/atlas/V4_DIAG_PF, ATLAS-only, verified): TANOS 300 K Program charge at 100 us PFon -2.229e-14 (= V4), PFoff
  -3.698e-14 (still rising; V4 77 K -3.322e-14) -> the 300 K saturation is PF emission. With PF on the emitted electrons vanish: at
  100 us S/D -2.64e-9 A/um, gate 4.7e-12, blocking 7.4e-14, dQ/dt 5.9e-12 (terminal sum not = -dQ/dt; PFoff and the other V4 cases
  conserve). So the 300 K TANOS loss size is not reliable (no retrapping, no gate current); report the range -2.23e-14..-3.70e-14.
- PF sink analysis (DIAG_PF .str, PFon 100 us, x = 1.5 um): nitride CB electron current Jn_y 0.263 A/cm2 (= S/D current) from the tunnel
  side to y -0.0061, falling to 0.032 at the top nitride row; Jn into Al2O3 ~1e-30. Removal rate (1/q dJ/dy) = SONOS.RATES 832 =
  sigma*v*n*(Nt-nt) (capture), yet nt in those rows stays nearly constant (PFoff: nt grows at the 832 rate). Reading: PF emission removes
  trapped electrons without returning them to the nitride CB (manual Eq. 3-583/3-587 says it should). Gross Eq. 3-590 emission with
  eps 7.5 would be ~14x the observed removal, so ATLAS's e_n is lower than that estimate. Not yet confirmed by a direct test.
- DIAG_FD (not run): atlas/V4/DIAG_FD/SONOS/{300,77}/DIAG_FD_SONOS_<T>K.in (make_diag_fd.py) = DIAG_INJ + FERMIDIRAC on all 3 MODELS lines.
- DIAG_SINK (not run): atlas/V4/DIAG_SINK/TANOS/300/DIAG_SINK_TANOS_300K_{PFon,noEmit,TAU}.in (make_diag_sink.py): LOAD the V4 TANOS
  300 K PGM .str (0 V), hold 0 V to 1 s (make_cryo retention METHOD), SONOS.CURR log, .str at 1 ms / 1 s; PFon / no emission / tau 1e-4 s.
  Run in the V4 TANOS 300 folder. Conservation test of the emission term (also the retention condition).
- DIAG_FD RESULT (results/atlas/V4_DIAG_FD, ATLAS-only, verified): with FERMIDIRAC the channel->nitride current is 3.45e-9 (300 K) /
  3.80e-9 A/um (77 K), ratio 0.91 (Boltzmann 6.01); surface Ef-Ec 198.5 / 204.4 meV; oxide field equal. Diagnosis confirmed: add
  FERMIDIRAC at both T (300 K injection also x4.2 -> all P/E results change, also vs the team 300 K original).
- DIAG_SINK RESULT (results/atlas/V4_DIAG_SINK, ATLAS-only, verified): 0 V hold 1 s, PFon = noEmit (Q 1 s -1.73969 vs -1.73996e-14;
  22 % loss = back-tunnelling, integral matches within 3 %). At 0 V the nitride field is 0.1-1.7 MV/cm (Eq. 3-590 <= 0.1 /s), so the
  test did not reach the emission regime: PF sink not tested by it. TAU 1e4 /s: steady -6.5e-13 A/um tunnel-out with almost no charge
  loss and no terminal current (inconsistent bookkeeping with strong emission).
- PF cause hypothesis (manual): PF.NITRIDE sets the DYNASONOS trap emission rate (Eq. 3-590, removes trapped electrons in transients)
  AND adds the PF generation term to the electron continuity equation (manual 3.14), which "only applies to steady state simulations".
  If the generation term is off in transients, emitted electrons never reach the nitride CB (Program sink); in static solves it feeds
  free electrons while traps are frozen (diag B1). DIAG_PF2 (not run): atlas/V4/DIAG_PF2/TANOS/300/DIAG_{HF,RET}_TANOS_300K_{PFon,noEmit}.in
  (make_diag_pf2.py, no FERMIDIRAC so results compare with DIAG_PF/SINK): HF = LOAD V4 PGM, ramp to +12 V (Program ramp form), hold to
  10 ms, .str 10 us/1 ms/10 ms; RET = 0 V hold to 1e4 s (retention METHOD), .str 1 s/100 s/1e4 s. Run in the V4 TANOS 300 folder.
- DIAG_PF2 RESULT (results/atlas/V4_DIAG_PF2, ATLAS-only, verified): +12 V 10 ms: noEmit conserves (int TunE 1.635e-14 = dQ within 3 %),
  PFon loses all injected electrons (int TunE 1.487e-13, Q -2.229 -> -2.092e-14, blocking current ~0). 1 ms .str: interior PF emission feeds
  the CB (Jn grows where 832 < 0); the flow reaching the top nitride row (blocking interface, 1.18e-3 A/cm2) is captured there and
  vanishes (row not filling, no current into Al2O3/gate); PFoff accumulates there. Sink = blocking-interface row with PF on under
  positive gate bias. 0 V 1e4 s: PFon extra loss 1.22e-15 = extra tunnel current to the channel 1.32e-15 -> conserving at 0 V
  (retention OK). Thermal part 5 % vs back-tunnelling 47 % of the initial TANOS charge by 1e4 s at 300 K.
  Proposed fix (not applied): Program transient with ^pf.nitride (tau removed), Erase/retention with pf.nitride.
- DIAG_PF3 (not run): atlas/V4/DIAG_PF3/TANOS/300/DIAG_HF3_TANOS_300K_{noGate,pfbar}.in (make_diag_pf3.py) = DIAG_HF PFon with one change:
  noGate = INTERFACE nom.dist=0.001 (all gate-side DYNASONOS tunnelling paths off; manual default 1 um); pfbar = NITRIDECHARGE pf.barrier=@Enit.
  Candidate causes of the blocking-interface sink: (1) gate-side tunnelling not counted in BlkE/gate current (sink gone with noGate),
  (2) PF emission at the N.I interface nodes not returned to the CB (sink stays with noGate). Run in the V4 TANOS 300 folder.
- DIAG_PF3 pfbar RESULT (results/atlas/V4_DIAG_PF3, ATLAS-only, verified): identical to DIAG_HF PFon (log columns and .str equal to 1e-15):
  explicit PF.BARRIER = ELEC.DEPTH changes nothing; no sign that PF alters the depth used by other terms. noGate result pending.
- DIAG_PF3 noGate (INTERFACE nom.dist=0.001) was REFUSED by ATLAS: "Error: No valid tunnelling paths in DYNASONOS model, Increase NOM.DIST
  length" (aborted at the INTERFACE line). Replaced by heavyGate (not run): Al2O3 MATERIAL mc=0.3 -> mc=10 (only change vs DIAG_HF PFon;
  WKB exponent x5.8, gate-side electron tunnelling ~0 while paths exist; nc300 fixed so DOS unchanged). Sink gone -> gate-side tunnelling
  missing from the current bookkeeping; sink stays -> PF emission at the N.I interface nodes.
- DIAG_PF3 heavyGate RESULT (results/atlas/V4_DIAG_PF3, ATLAS-only, verified): gate-side tunnelling suppressed (blocking current 1e-16 ->
  1e-25 A/um, top-row 830 -6.8e18 -> -1.5) but netcharge equals DIAG_HF PFon within 2e-6 and the top-row nt/n/Jn/832 are identical.
  -> The PF sink is NOT gate-side tunnelling. CAUSE: PF emission at the blocking-interface nitride nodes (N.I double points) removes
  trapped electrons without returning them to the CB or to any current; interior PF emission is correct; PF off -> electrons accumulate.
  Fix options: (A) Program transient with ^pf.nitride (tau removed), PF on for Erase/retention (both conserving); (B) keep PF, set the
  acceptor trap density to 0 on the blocking-interface row with F.NITACC (C-interpreter nitacc(), manual App. A; prototype from
  `atlas -T`), then test with DIAG_HF. Report to Silvaco.
- DIAG_PF4 step 1: atlas/V4/DIAG_PF4/MAKE_TEMPLATE.in (DeckBuild SYSTEM statement, `atlas -T template.lib`, manual) writes the C-Interpreter
  template; the nitacc() prototype from it is needed for the F.NITACC fix (blocking-interface row trap depth). Not run.
- CORRECTION (row check, DIAG_HF PFon .str 1 ms/10 ms, quasi-steady): integrated SONOS.RATES 832 over the nitride = injection (1.54e-11
  A/um), but trapped charge does not grow; per row |832| is ~100x the actual d(nt)/dt in EVERY row (both signs: net capture at the gate
  side and tunnel side, net emission in the middle). So the "blocking-interface row only" localization is NOT established; the PF
  trap-emission term and the CB generation term disagree throughout the nitride, losing exactly the injected flux overall (strong-
  emission transients only; 0 V conserving). Location to be decided by DIAG_PF4.
- DIAG_PF4 (not run): atlas/V4/DIAG_PF4/TANOS/300/{nitacc_B1.lib, nitacc_B3.lib, DIAG_HF4_TANOS_300K_B1.in, _B3.in} (make_diag_pf4.py).
  nitacc() prototype from the user's `atlas -T` template: int nitacc(int ireg,double x,double y,double *conc,double *energy_depth), x/y um.
  Team values except depth 3.0 eV (PF off, traps kept) for B1 y < -0.0099 (interface row) / B3 y < -0.0069 (gate-side 3 nm). One change vs
  DIAG_HF PFon (f.nitacc=). Result identical to PFon -> function not applied. Run in the V4 TANOS 300 folder with the .lib files.
- DIAG_PF4 RESULT (results/atlas/V4_DIAG_PF4, ATLAS-only, verified): F.NITACC applied. B1 (top row PF off) Q(10 ms) -2.266e-14, retained
  0.3 % of the injected; after the top row fills (~1 ms, nt 5.0006e19) the nitride CB current 1.12e-3 A/cm2 (= injection) still flows into
  the nitride/Al2O3 node and vanishes there (n 1.5e-10, no capture, Al2O3 Jn 1e-51, gate 2.8e-14 A/um) -> L2: loss at the blocking N.I node
  WITHOUT PF at that node; the "PF emission at the N.I nodes" conclusion is WRONG. B3 (top 5 rows PF off) -3.978e-14, retained 77 % (BE) /
  67 % (trap.): rows fill, flux to the node rises (4.9e-5 A/cm2 at 10 ms) -> only delays L2, not a fix. L1: in the first 10 us all PF runs
  lose stored charge (-2.4 / -2.2 / -1.2 x injected for PFon / B1 / B3; noEmit +0.99) before electrons reach the node: loss inside PF rows
  (trap occupancy does not follow 832). N.I ratio r = n_nit/(n_ox exp(dEc/kT)): tunnel side 1.00, blocking side 162-201 (also noEmit).
  Hypothesis: false solution (nitride n 1e6-1e11 and Al2O3 n 1e-41-1e-20 below CLIM.DD ~3e13, X-norm convergence, manual 21.5.9).
- DIAG_PF5 (not run): atlas/V4/DIAG_PF5/TANOS/300/DIAG_HF5_TANOS_300K_{CX6,NOX,INS}.in (make_diag_pf5.py) = DIAG_HF PFon with one change:
  CX6 cx.tol=1e-6 on every METHOD; NOX ^xnorm on every METHOD (RHS-only convergence); INS Al2O3 MATERIAL insulator. Run in V4 TANOS 300.
- DIAG_PF5 RESULT (results/atlas/V4_DIAG_PF5, ATLAS-only, verified): CX6 (cx.tol 1e-6) = PFon to 6 digits; INS (Al2O3 insulator, applied: Al2O3
  carrier fields 0) = PFon (Q 10 ms -2.09204 vs -2.09198e-14, top nitride node still absorbs 1.413e-3 A/cm2). -> not the X-norm tolerance,
  not the Al2O3 carrier/thermionic partner. NOX (^xnorm) aborted at the first step: hole RHS floor 1.05e-17 A/m > CR.TOL 5e-18 (electron RHS
  1e-28); unrelated to the loss. NOX2 (not run) = ^xnorm cr.tol=1e-16 on every METHOD (still ~9 orders below the lost flux per node).
  Remaining reading: loss inside the DYNASONOS + PF.NITRIDE transient equations (L1, L2); ^pf.nitride (tau removed) conserves 98 %.
- NOX2 (^xnorm cr.tol=1e-16) failed identically to NOX (same numbers to the last step; printed continuity RHS criterion still -17.3, so the
  cr.tol setting was not used; p rhs floor 1.05e-17 A/m from t = 0). RHS-only convergence is not usable. Remaining no-run check: n rhs column of
  converged iterations after ~1e-4 s in the PFon/CX6 ATLAS output (< 5e-18 A/m -> loss is inside the solved equations, not a residual).
- HOLES (results/atlas/V4_DIAG_PF6/README.md, from existing .str): netcharge = q(int pt - int nt) (5 digits). With PF on, trapped holes grow
  1.55e-16 -> ~2.3e-15 C/um by 1 ms with no hole current (no-emission: constant); most of the early "loss" (first 10 us) is this hole build-up;
  free holes 9.5e18 at the tunnel-side nitride node. Electrons still lost (10 ms: 1.49e-13 injected, trapped +5.9e-16). Early net loss rate
  2.6e-11 A/um for steps 4e-11..3e-6 s -> not a time-integration error. Team originals: no pf.nitride (TAU.N 1e-4), no HOLE.DEPTH (mine).
- DIAG_PF6 (not run): atlas/V4/DIAG_PF6/TANOS/300/DIAG_HF6_TANOS_300K_{CAPLO,PFB3,HD3,NOHT,RATE}.in (make_diag_pf6.py): CAPLO = noEmit +
  sigmat.n 1e-17 (L2 without PF); PFB3 pf.barrier=3.0 (electron PF off); HD3 hole.depth=3.0 (hole PF off); NOHT nt.p=0; RATE = PFon to 1 ms
  + 1 us at dt.max 1e-8 with .str (per-node trap rate vs 832). Run in the V4 TANOS 300 folder.
- DIAG_PF6 RESULT (results/atlas/V4_DIAG_PF6, ATLAS-only, verified): PFB3 (pf.barrier 3) = no-emission exactly; HD3 (hole PF off) and NOHT (no hole
  traps) still lose electrons -> electron PF drives the loss; holes created only with electron PF AND hole traps. CAPLO (no PF, sigmat.n 1e-17):
  electrons reach the Al2O3-side node, pile up (n 2.2e14) and leave as counted blocking current (94 % balance) -> that node is not an absorber
  without PF. RATE (1 us at dt <= 3e-8 s from the 1 ms state): trapped electrons +1.532e-17 vs injected 1.534e-17 (99.9 %); per row trap rate =
  SONOS.RATES 832 and emission = Eq. 3-590 within 1 % -> PF formula correct; the loss is a TIME-STEP effect: NOHT retained 0.999 / 0.975 / 0.745 /
  ~0 for dt < 1e-8 / 1e-8..1e-7 / 1e-7..1e-6 / >= 1e-6 s (max PF rate 2.2e5 /s). rto.xml: electron RHS at accepted steps 1e-13.3 A/m (X-norm
  acceptance), far below the lost flux -> not a residual. ^xnorm lines printed "Must specify XNORM, RHSNORM, RXNORM or BOTHNORM".
  CORRECTION: fresh +16 V Program with NO emission (DIAG_PF PFoff) keeps only ~80 % (capture sigma*v*n up to 1e7 /s in filling rows): loss
  whenever (capture+emission)*dt >~ 0.1, PF or not. "PF off conserves 98 %" holds only for the slow +12 V hold. At +16 V PF rate 7e6..1.4e7 /s
  -> dt ~1e-9 s needed (~1e5 steps at ~8 s/step): impractical. Manual METHOD QUASI (default TRUE, quasistatic approximation) is the suspect.
- DIAG_PF7 (not run): atlas/V4/DIAG_PF7/TANOS/300/{DIAG_HF7_TANOS_300K_QOFF.in, DIAG_PF7_TANOS_300K_QOFF_PFon.in, _QOFF_PFoff.in} (make_diag_pf7.py)
  = DIAG_HF PFon / DIAG_PF PFon / DIAG_PF PFoff with ^quasi on every METHOD line (only change). Run in the V4 TANOS 300 folder.
- DIAG_PF7 RESULT (results/atlas/V4_DIAG_PF7, ATLAS-only, verified): ^quasi changes nothing (HF and both fresh Programs byte-identical to the
  base logs). The manual lists no other DYNASONOS time-integration option; the remaining control is METHOD DT.MAX.
- DIAG_PF8 (not run): atlas/V4/DIAG_PF8/TANOS/300/DIAG_PF8_TANOS_300K_{ON_dt1n, OFF_dt1n, ON_dt100p}.in (make_diag_pf8.py) = DIAG_PF fresh +16 V
  Program with the hold replaced by fixed steps: dt.max 1e-9 to 2 us (.str 0.25/0.5/1/2 us), PF on / off; ON_dt100p = dt.max 1e-10 to 0.25 us
  (dt convergence); ON_dt1n_FD = ON_dt1n + FERMIDIRAC on the 3 MODELS lines (V5 physics; V4 has no FD). Purpose: conserving references for the first 2 us and whether the stored charge saturates (then 2 us fixes the 100 us
  state). ~2000-2500 steps each (~8 s/step seen before -> ~4-6 h). LOAD nothing.
- DIAG_PF8 RESULT (results/atlas/V4_DIAG_PF8, ATLAS-only, verified): fresh TANOS 300 K +16 V Program with fixed steps. dt 1e-9 vs 1e-10 s: Q ratio
  0.971 at 5 ns -> 0.9975 at 250 ns (converged). Fine steps PF on/off: Q 2 us -2.279e-14 / -2.250e-14 (on/off 1.0005/1.0019/1.0057/1.0130 at
  0.25/0.5/1/2 us; PF on stores MORE: emitted electrons retrap toward the gate, tunnel field higher; blocking current 3e-13 vs injection 2e-9 A/um).
  The V4 PF-on saturation (-2.229e-14 at 100 us) is the artifact. Default V4 steps (dt ~0.4 t) vs fine: PF on 0.884 (65 ns) -> 0.827 (1.8 us,
  growing); PF off 0.890 (65 ns) -> 0.956 (1.8 us, shrinking). No saturation: +2.87e-15 C/um per doubling of t (log-linear) -> a 2 us
  reference does not fix 100 us; 1e-9 s over 100 us = 1e5 steps (~220-350 h), not practical. ON_dt1n_FD: injection 5.6x at 1 ns, Q 1 us
  -2.577e-14; hole runaway 172-275 ns (tunnel hole current 1e-20 -> 4.3e-7 A/um, x2.3 per step; hole traps full 1e19 in y -0.0092..-0.0061;
  Si surface hole QFL displaced 14.3 eV, p 1e-244; reading: sub-CLIM.DD Si hole QFL used in the DYNASONOS Si VB occupation), decays by
  500 ns; NaN at 1.529 us (log smooth, cause not identified).
- DECISION (user, 2026-11-30, provisional, team to confirm): P/E pulses WITHOUT emission (^pf.nitride + tau.n/tau.p removed; with PF off and
  tau kept ATLAS would emit at 1/TAU.N = 1e4 /s at both T), retention keeps PF. Team discussion doc: atlas/PE_ISSUES_TEAM_KO.md (problems 1-8).
- V5TEST (not run, slimmed 2026-11-30 after the user objected to 10-17 h REF runs): atlas/V5TEST/make_v5test.py -> atlas/V5TEST/<DEV>/<T>/V5T_*.in,
  plan/criteria/time estimates atlas/V5TEST/README_KO.md. All P/E tests = V4 + FERMIDIRAC on every MODELS line + no tau + ^pf.nitride in pulses
  + sonos.curr/sonos.rates. Hold steps D<N>: dt.max = decade end / N (D50/D100/D200; error of D<N> ~ Q(D<N>) - Q(D<2N>), no fine reference).
  TANOS P_D{50,100,200} (fresh Program 100 us) and E_D{50,100,200} (Erase 500 us from the V4 TANOS PGM .str) at both T; at 300 K D100 is
  inside P_/E_PFTAIL (+ 0.2 us no-emission control + 1 us PF ON at dt.max 1e-9 at the pulse voltage: PF effect after a LONG pulse, Hur 2023
  pulses 1-5 us vs ours 100/500 us, TANOS +16 V emission times 0.1-25 us); E_PFON/E_PFOFF (300 K, Erase dt.max 1e-9 to 1 us, PF the only
  difference); SONOS R2GO (part 1 semiconductor + 2nd go atlas = V3 SONOS_READ, must equal STATIC_SONOS_* + 3rd go atlas with FD). TANS after
  the step choice. Measured step cost: V4 300 K ~9 s, 77 K ~16 s; FD 300 K 12.6 s (estimates use 13/22 s). V5 P/E per device/T: D50 ~4/7 h,
  D100 ~6/10 h (V4 1.8/3.1 h). Batch: deckbuild -run -ascii <in> -outfile <out> (DeckBuild manual 3.2).
- V5TEST LOAD FIX (2026-11-30): R2GO 300/77 stopped at the first LOAD ("Could not open MASTER file SONOS_PGM_...|_temp_300|.str"); the user's
  folder (thinclient drive, Windows view) holds the copied V4 files as SONOS_PGM_nt_5e+19%7C_Et_1.2%7C..._temp_300%7C.str ("|" shown as %7C).
  make_v5test.py literal_loads(): every LOAD of a V4 file (R2GO, all E_ decks) now names the %7C file literally. Not run yet.
- V5TEST R2GO 77 K run 2 (user screenshot, 2026-11-30): the %7C LOAD worked (structure read), then the first static solve after LOAD
  (part 1: V4 SONOS PGM state computed WITHOUT FD, semiconductor stack, MODELS with fermidirac, 77 K) gave NaN in the n/p RHS at Newton
  iteration 1 ("Not A Numbers found in currents", "Cannot trap"). V4 (no FD) did the same LOAD + solve prev at 77 K fine -> FD + LOADed
  no-FD state is the trigger (not proven which term). Fix (not run): R2GO part 1 without LOAD (fresh device + 1 ns transient); R2GO part 3
  and all E_ decks: LOAD + solve prev with ^fermidirac, then fermidirac (part 3: solve prev again; E_: the Erase transient). Open for V5:
  LOAD + static solve of an FD-computed state at 77 K (V5 Erase start) not tested; alternative: Erase as a continued transient (no LOAD).
- V5 DECKS (2026-11-30, not run; user: "minimum tests, then apply"): atlas/V5/make_v5.py -> atlas/V5/<DEV>/<T>/<DEV>_<T>K.in (SONOS/TANOS/TANS,
  only set temp differs). Part 1 (stack semiconductor): V4 + FERMIDIRAC, no tau, ^pf.nitride in pulses, D100 holds, 1 us 0 V holds at
  dt.max 1e-8, Erase continues from the Program state in the same transient run (no LOAD; RELATIVE ramp/holds), sonos.curr in TRNS logs.
  Part 2 = second `go atlas` with the stack as insulators in the header, V4 read blocks without the in-run material switch (V3 SONOS_READ
  form, no FD), team ranges. Output names = V4 names (do not run in V4 folders). check_deck: only "pulse rise with pf.nitride off".
  Minimal plan given to the user: run V5 TANOS 300/77 + V5TEST P_D50 300/77 (step check vs the D100 Program); other V5TEST decks dropped
  (PF-effect tests postponed, report the limitation). SONOS/TANS V5 after TANOS works (or in parallel if cores allow).
- V5 order corrected (user, 2026-11-30): SONOS first (agreed plan: SONOS, then TANOS). Step-check decks atlas/V5/<DEV>/<T>/<DEV>_<T>K_PD50.in
  (make_v5.py d50_check: V5 part 1 to the end of the Program hold with D50 instead of D100, only difference; no saves; log TRNS_PGM_D50_*).
  Run now: V5 SONOS 300/77 + SONOS PD50 300/77. TANOS/TANS afterwards (the V5TEST TANOS P_D50 decks are superseded by the PD50 decks).
- Step check FIRST, then the full decks (user, 2026-11-30): make_v5.py step_check() writes <DEV>_<T>K_PD100.in (= the V5 Program to 100 us,
  identical lines except the log name TRNS_PGM_D100_ and no saves) and _PD50.in (steps 2x). Plan: run SONOS PD50+PD100 (300/77), compare
  Q(100 us); pass (<= 1 %) -> SONOS full decks; TANOS/TANS have faster injection -> their own PD50/PD100 check before their full decks.
- V5 SONOS PD50 with FD on every region (results/atlas/V5_SONOS_PD_allFD, ATLAS-only, verified): 300 K non-physical tunnel-oxide hole current
  from 3.3 us (up to 1.1e-8 A/um, sign changes, charge jumps, 1466 steps instead of ~300) with PF OFF -> hole runaway tied to FD, not PF;
  77 K clean, Q(100 us) -1.442e-14 C/um (no-FD 77fix -4.97e-15). V5 decks now: FERMIDIRAC only in silicon ("models material=silicon
  fermidirac temperature=@temp" after the header MODELS line), all other MODELS Boltzmann. Step check to redo with these PD50/PD100 decks.
- V5 STEP = D50 (user, 2026-12-01: no time for D100; measured with FD on all regions, 4 runs in parallel: 300 K 10.6 s/step (PD50 1466
  steps 4.3 h), 77 K 26.5 s/step (334 steps 2.46 h) -> full deck D50 ~4 h (300 K) / ~9.5 h (77 K), D100 ~5 / ~13 h for SONOS). make_v5.py
  N_FULL = 50; PD50 = the full-deck Program exactly (checked for all six), PD100 = 2x finer. Step check: 300 K new PD100 vs the full
  deck TRNS_PGM log; 77 K the running old (all-region FD) PD100 vs the finished old PD50 (and old PD50 vs the new full-deck Program
  shows whether Si-only FD changes 77 K). D50 error ~ 2 x (Q_D50 - Q_D100).
- V5 300 K RESULT (results/atlas/V5_300K, ATLAS-only, verified; decks = repo decks): SONOS 3.21 h, TANOS 3.42 h, no errors. VT 1e-9 A
  init/PGM/ERS: SONOS 0.2458/4.6914/1.3315 V (MW 3.360; team original 1.753), TANOS 0.4961/7.5491/0.2973 V (MW 7.252). PGM charge SONOS
  -1.352e-14 (team -8.357e-15), TANOS -4.486e-14; ERS SONOS -3.131e-15 (76.8 % removed), TANOS +1.234e-15 (over-erased). Read in the 2nd go
  atlas OK (initial VT = V3/V4 initial, SONOS gm equal 2.44e-5 for all states). No hole runaway with FD in Si only (tunnel hole current <=
  3e-20 A/um). TANOS PGM VT 7.55 V near the end of the team range 1->8 V (max gm not reached) -> widen the TANOS PGM read range before 77 K.
  Step check (PD100) not uploaded yet.
- MY DECK BUG (2026-12-01): every V5 deck (full, PD50, PD100, also V5TEST R2GO) kept tau.n/tau.p on the part-1 NITRIDECHARGE line (make_v5.py
  edited the line by an index that the FD MODELS insertion had shifted). So the V5 300 K runs and the V5_SONOS_PD_allFD runs had TAU emission
  (1e4 /s) in the pulses. Fixed and regenerated (only that line changes; part-2 reads keep tau, static). V5 300 K P/E values are not the intended
  result; rerun. Trend check of those runs (results/atlas/V5_300K/README.md): Id-Vg rigid shifts, 1-D dVT from .str = read within 3 mV, Gauss law
  across the nitride exact, Program stored/injected 0.95-0.97; trapped holes appear with no hole current (SONOS ERS 2.3e-15 C/um, -0.72 V) ->
  probably tau.p (not proven; recheck after the rerun). .str at 0 V show no pulse current density (team saved PGM/ERS at pulse bias).
- V5 decks (2026-12-01, user): (1) extra .str at the end of each pulse with the gate still at +16 V / -12 V (<DEV>_PGM_pulse_*, <DEV>_ERS_pulse_*):
  the team decks saved PGM/ERS there (band + current density during the pulse); V3-V5 had replaced it by the 0 V save (needed for the LOAD reads)
  without keeping the pulse-bias save (my omission). (2) TANOS PGM read 2 -> 9 V (team 1 -> 8). PD decks unchanged. check_deck: only the
  intended "pulse rise with pf.nitride off". Not run.
- V5 STEP CHECK (results/atlas/V5_PD100_stepcheck, ATLAS-only, verified; tau-bug versions on both sides): Q(100 us) D50/D100 SONOS 300 K 0.9962,
  TANOS 300 K 0.9981 -> D50 error ~0.8 % / ~0.4 %, D50 kept. Old 77 K D100 (FD everywhere) stopped at 2.2 us: from 0.58 us hole current
  1e-69 -> 1e-22 A/um and dt stuck near 1e-9 s from 1 us (1346 steps for 1.2 us); 77 K step check not available. Watch the new 77 K full run.
- V5 RUN 2 (results/atlas/V5_run2, ATLAS-only, verified; tau removed): VT 1e-9 A init/PGM/ERS, MW: SONOS 300 K 0.2458/4.7360/2.2655 (2.471),
  SONOS 77 K 0.6557/5.2395/3.0958 (2.144), TANOS 300 K 0.4961/7.7673/0.5051 (7.262), TANS 300 K 0.4101/5.8595/0.4093 (5.450). Trapped holes ~0
  (tau.p made them; V5_300K superseded). SONOS 77 K: charge deeper (centroid 1.71 vs 0.88 nm) -> Erase removes 45 vs 54 %. 77 K no slowdown
  (7.8 h). TANS: 1 ns ramp stores only 72-75 % of the injection (1.2e-4 A/um, dt 2e-11), Program stored/injected 0.86; 20 % lost in the 1 us
  at 0 V after the pulse (1 nm back-tunnelling). Pulse .str: tunnel-oxide |J| ~0 (tunnelling not nodal), nitride shows the electron flow.
- TANS STEP TEST (not run): atlas/V5/TANS_STEPTEST/300/TANS_STEP_300K.in (make_tans_steptest.py) = V5 TANS 300 K part 1 up to the 0 V state after the
  Program, with ramp 0.1-1 ns dt.max 5e-12 (V5 2e-11), 1-10 ns 5e-11 (2e-10), fall edge 5e-12 (2e-11), 1 us at 0 V in 1e-10/1e-9/1e-8 parts
  (1e-8). Outputs *_TST_*; check_deck 0 problems. Compare with V5_run2: Q(10 ns), Q(100 us), post-pulse loss (20 % in run 2), window balances.
  Estimates: test ~1050 steps ~3.5-4 h (300 K, 12.4 s/step from run 2); full TANS deck with all these steps ~2170 steps ~7.7 h (300 K), ~16 h (77 K).
- V5 run 2 other data (results/atlas/V5_run2/README.md "Other data"): Gauss law holds in all 20 .str; netcharge monotonic; TANS Erase hole
  injection 5e-18 C/um = trapped holes; TANS post-pulse loss = first ~0.8 nm of nitride emptied; SONOS 300 K Erase gate injection into the 2
  blocking-side rows (0.05 %); TANOS Erase leaves a thin band 1.3-2 nm from the tunnel oxide (same in V4, path unknown, VT effect 9 mV);
  SONOS 77 K blocking-interface pile-up; TANOS PGM fills 12/15 rows to Nnit.
- TANS STEP TEST RESULT (results/atlas/V5_TANS_steptest, ATLAS-only, verified): 4x smaller steps give the same Q from 2 ns on (100 us and after the
  0 V hold equal to 5-6 digits) -> V5 TANS steps converged, no rerun. The run-2 ramp "stored/injected 0.72" was integration of the logged current
  over coarse steps (0.915 with fine steps, Q unchanged); my "TANS Program charge up to 15 % low" was wrong. Post-pulse loss 19.9 % = tunnel current
  (1.3 %) -> real back-tunnelling.
- TANS 77 K (results/atlas/V5_run2, ATLAS-only, verified): VT 0.7432/4.7428/0.7445 V, MW 3.998 V (300 K 5.450); Program -3.448e-14 at the pulse end
  (300 K -4.476e-14; equal to 10 ns, weaker slow growth after), -21.8 % in the 1 us at 0 V; Erase 98.0 %. 7.9 h. TANOS 77 K still running (user).
- TANS vs SONOS Program at 77 K (results/atlas/V5_run2/README.md, ATLAS-only, from run-2 logs/.str): TANS 1 nm oxide drops only 1.0-1.2 V < the
  ~1.56 eV Si->nitride CB step, so with stored charge the nitride CB at the tunnel interface sits above the Si Fermi level (+0.344 / +0.077 eV
  at 300 / 77 K) -> thermally assisted injection; stored charge grows log-linearly 10 ns-100 us, slope 300/77 = 4.08 (T ratio 3.90). SONOS
  (3 nm) nitride CB 0.93 eV below Ef, slope ratio 0.94. TANOS (3 nm) expected SONOS-like (not verified).
- TANOS 77 K V5 (results/atlas/V5_run2/README.md, ATLAS-only, verified): VT 0.8516/7.9082/0.9751 V, MW 6.933 V (300 K 7.262); 21.6 h. Program charge
  equal at 100 us (-4.460 vs -4.459e-14): 77 K ahead 9-11 % to 10 us (nitride CB at the tunnel interface below Ef, SONOS-like, as predicted), then
  37 % of the 77 K injection leaks through Al2O3 (blocking row full); centroid 3.34 vs 2.81 nm. Erase 97.1 vs 99.8 % (residual in the blocking row).
  Erase 100-500 us used 2836 vs 292 steps (ATLAS step control, cause not identified).
- Al2O3 band values DECIDED (team, 2026-12-02): keep the current deck values (Eg 9.0, chi 0.9 = SiO2; eps 9.3), team reasoning "Al2O3 Eg/chi similar to
  SiO2". Deck nitride->Al2O3 CB barrier 1.7 eV (.str). Label TANOS/TANS gate-leakage results "Al2O3 with SiO2 band values".
- 77 K MW split (results/atlas/V5_run2/README.md, no new run): dMW = PGM + ERS parts: SONOS -0.327 = +0.093 - 0.420, TANOS -0.329 = -0.215 - 0.114,
  TANS -1.452 = -1.450 - 0.002. SONOS/TANOS loss = deeper charge at 77 K: capture rate sigma*v_th*n*(Nt-nt) with lattice v_th = sqrt(3kT/m)
  (manual p.133/312), sigma and mun fixed; capture length mu*E/(sigma*v_th*Nt) 0.75/1.5 nm = SONOS centroids 0.82/1.68 nm. TANS = injection
  only into the nitride CB above the channel CB (manual p.313, no direct trap tunnelling in the program lineup). Hur 2023 "MW at 77 K is
  comparable to that at the RT": Section 3, p.3-4, Fig 4 vs Fig 6 (SONS, 4.5-6.5 V, 0.2-5 us, MW <= ~0.42 V); DC +-5 V sweep MW RT 0.91 V
  (Sec 2) vs 77 K 0.75 V (Sec 3).
- TEAM RETENTION 300 K (results/atlas/team_retention_300K/README.md, team decks, ATLAS-only, checked): NIT.N 1e19 start, PF on, 64-bit, 3e8 s.
  Q/Q0 3e8 s SONOS 0.279, TANOS 0.326, TANS 1 nm 0.179. Balance OK to ~1e4 s; later currents below the solver residual. Our run3 300 K SONOS
  retention agrees to 1e4 s (0.753 vs 0.703) but not at 3e8 s (0.634 vs 0.279), cause not identified. All three post-retention reads INVALID
  (netcharge 0 after plain SOLVE INIT, |Id| 0.1 A flat); TANS PGM read invalid (3.3 mA flat). Use only Q(t).
- TEAM RETENTION 77 K (results/atlas/team_retention_77K/README.md, team decks with set temp=77 only, ATLAS-only, checked): initial/NIT.N/PGM read
  ran at 300 K (only the retention MODELS line has temperature=); retention transient at 77 K (z 77, RETEN .str bulk Ev-Ef 0.0171 eV) but the
  MODELS line is after CONTACT/METHOD. Q/Q0 3e8 s 77/300 K: SONOS 0.426/0.279, TANOS 0.510/0.326, TANS 0.421/0.179; SONOS 1e4 s 0.640 vs 0.703.
  Post-retention reads invalid. Blocking-side pile-up 3.4-3.9e19 at 77 K. Our make_cryo SONOS 77 K 0.453 agrees with the team 77 K 0.426,
  but the 300 K values differ (0.634 vs 0.279): the 77-vs-300 verdict depends on resolving the 300 K difference (-160 test).
- RET SONOS decks (not run; user: only the required changes, SONOS only, files separate from the MW decks): atlas/RET/make_ret_sonos.py ->
  atlas/RET/SONOS/{300,77}/SONOS_RET_<T>K.in from the team deck (atlas/RET/team_original/SONOS_retention.in). Changes only: MODELS with
  temperature= before CONTACT, reads moved to a second go atlas (stack insulator, LOAD, small drain steps, team ranges), same read models
  (srh ^pf.nitride), NIT.N 66 steps, Nnit 5e19. Kept: 64-bit, no ni.min, retention 'models mos srh pf.nitride', solve init sonos, METHOD.
  Outputs SONOS_RET_<kind>_..._${temp}K.<ext> (user: structure name first, temperature last; kinds initial/PGM/RETEN/TRNS_Retention). check_deck: only line 199 (solve init sonos with PF on, kept as in the team run).
- RET SONOS RESULT (results/atlas/RET_SONOS/README.md, ATLAS-only, checked; decks = repo): VT 1e-9 A init/PGM/3e8 s 300 K 0.2450/3.1564/0.9677,
  77 K 0.6520/3.5623/1.7124 V; dVT kept 24.8 vs 36.4 %, Q/Q0 0.279 vs 0.426. 77 K applied everywhere (SS 22.9), reads valid (netcharge =
  state, gm equal, rigid shifts). Retention transient identical to the team runs (4 digits). 77 K reads: 64-bit current floor 2-5e-13 A
  (VT +-20 mV). Difference forms after 1e4 s, where the balance is not checkable.
- RET SONOS P160 (not run; user chose the precision test): atlas/RET/SONOS/{300,77}/SONOS_RET_P160_<T>K.in = RET decks with only simflags="-160"
  on both GO lines, outputs SONOS_RET_P160_*. Question: do Q(t) after 1e4 s / the 3e8 s VT change with precision; does the 77 K read floor go.
- RET SONOS P160 RESULT (results/atlas/RET_SONOS_P160/README.md, ATLAS-only, checked): NIT.N box = nitride region exactly; 64-bit fills the
  blocking-side edge row and not the tunnel-side one, -160 the reverse (rounding) -> Q0 -1.0131e-14 vs -9.909e-15, PGM VT 3.1564 vs 3.1906 V
  (300 K), -160 loses 7.9 % in 1 s (tunnel-side row). Not a pure precision test. VT 1e-9 A init/PGM/3e8 s -160: 300 K 0.2450/3.1906/0.9314
  (dVT kept 23.3 %), 77 K 0.6523/3.5963/1.6629 (34.3 %); Q/Q0 3e8 s 0.271 / 0.417 (64-bit 0.279 / 0.426): 77 K > 300 K at both precisions.
  -160 removes the read floor (77 K 1e-37 A). Logged tunnel current exceeds -dQ/dt after 1e4 s at BOTH precisions (same factors), so the
  "below the solver residual" reading is wrong; cause not identified. -160 does not explain the run3 300 K 0.634.
- RET retained-charge location (results/atlas/RET_SONOS_P160/README.md sec. 6): nitride interior keeps 13.3 % (300 K) vs 8.0 % (77 K) (-160;
  64-bit 15.3 / 9.6 %); the larger 77 K total is only the blocking-side edge row (81 % of the 77 K 3e8 s charge, 52 % at 300 K), filled
  without blocking current after 1e4 s. PF at <= 0.92 MV/cm cannot emit from 1.2 eV traps at 77 K -> mechanism not identified; the 77 K
  retention advantage in these runs rests on it.
- RET emission check (results/atlas/RET_SONOS_P160/README.md sec. 7): RETEN .str nitride free electrons 0.1-2.5e3 cm^-3 (77 K; PGM static
  1e-111) proportional to nt; implied trap emission sigma*v_th*n*(Nt-nt)/nt = 7.4e-5 /s in every interior row at 300 K AND 77 K (both
  precisions), field-independent; PF formula 2e-6..2e-5 (300 K), 1e-58 (77 K). A T-independent emission (tau 1.35e4 s) drives the
  redistribution/pile-up, not PF physics. Test (not made): retention with ^pf.nitride and tau removed.
- EMISSION FLOOR (results/atlas/RET_SONOS_P160/README.md sec. 8): same implied floor 6-7.5e-5 /s (my sigma*v_th) in SONOS RET 300/77 K and in TANOS
  300 K DIAG_SINK/DIAG_RET low-field rows and DIAG_HF6 PFB3 (pf.barrier 3 eV); absent with pf.nitride off (noEmit 1e-31). Calibration with
  DIAG_SINK TAU (1/tau) and PF high-field rows: ATLAS sigma*v_th is ~13x mine -> floor ~1e-3 /s, independent of T, field and trap depth,
  whenever pf.nitride is on. Leading hypothesis for the 77 K pile-up. Not yet confirmed by a dedicated run (PF on/off, tau on/off, 1 s, .str).
- FLOORTEST decks (not run, 2026-12-03): atlas/RET/SONOS/77/FLOORTEST/SONOS_FLT_{PFtau,PF,noPF}_77K.in (make_ret_floortest.py) = SONOS_RET_P160_77K
  part 1, retention 0 V to 1 s, .str 1 ms / 1 s with sonos.rates; PF = tau removed, noPF = tau removed + ^pf.nitride. User: PF must stay in the
  retention (temperature dependence is the point), so the key question is PFtau vs PF (can the floor go while PF stays). Est. ~15-20 min each.
- FLOORTEST RESULT (results/atlas/RET_SONOS_FLOORTEST, ATLAS-only, checked): PFtau = PF byte-identical (tau unused with pf.nitride on).
  PF vs noPF: nitride free electrons x1.000e27 in every row; with PF the interior rows lose 5.5e-6..2.9e-4 /s net (= 832) and the
  blocking-side edge row gains (+4.7e15 cm^-3 in 1 s), the rest tunnels out; noPF interior unchanged. 77 K PF formula ~1e-58 /s -> the
  floor is switched by pf.nitride, not by tau. Q(1 s) 0.920730 vs 0.920775 (first second = tunnel-side row back-tunnelling). Keeping PF
  (user requirement) keeps the floor; open: floor-only control (pf.nitride + pf.barrier >> Enit) at 300/77 K to separate the PF part.
- FLOORTEST analysis 2 (results/atlas/RET_SONOS_FLOORTEST/README.md sec. 4-5): with PF on the 77 K trap emission is 1.0000e-3 /s in every
  row (fit of 832 gives k 13.59 = TANOS calibration 13.6) = PF.B x 1e-16 (guess: exponential floored at 1e-16; test by changing PF.B only;
  manual states no limit). Eq. 3-590 > 1e-3 only above ~0.8 MV/cm at 300 K -> both T mostly at the floor in retention. Blocking-side pile-up:
  uncharged nitride Ec falls 0.14-0.15 eV toward the blocking side at 0 V (gate 4.05 eV vs p-Si); PGM hump splits the charge 75 % blocking
  side; at 3e8 s trap occupancy has one Fermi level over the blocking-side rows (nt/(Nt-nt) ~ exp(-dEc/kT)), 7.8 kT (77 K) vs 3.7 kT (300 K)
  from the edge row to the tunnel-side row -> 77 K advantage = kT of this distribution under the T-independent floor (reading, not tested).
  Web: literature/Silvaco pages blocked by the session network (search summaries only).
- FLOORTEST PFB10 (not run): atlas/RET/SONOS/77/FLOORTEST/SONOS_FLT_PFB10_77K.in = SONOS_FLT_PF_77K.in + pf.b=1e10 on NITRIDECHARGE (only change;
  outputs SONOS_FLT_PFB10_*). At 77 K Eq. 3-590 ~1e-58 /s, so PF.B changes only the floor: proportional -> e 1e-6 /s, nitride n ~1e3 x lower;
  absolute -> identical to PF. Run time like the other FLOORTEST decks (~20 min measured from the .str timestamps).
- FLOORTEST PFB10 RESULT (results/atlas/RET_SONOS_FLOORTEST/README.md sec. 6, ATLAS-only, checked): emission 0.99996e-6 /s (PF 1.0000e-3), free
  electrons / 832 / edge-row gain exactly 1/1000 of PF, Q(t) = noPF to 6 digits; initial/PGM identical -> floor = PF.B x 1e-16. Workaround keeping
  PF (not applied): pf.b and pf.a / K, pf.barrier = Enit - kT ln K per temperature (Eq. 3-590 and 3-757 unchanged, floor / K); K 1e10 ->
  pf.b 1e3, pf.a 1e-5, pf.barrier 1.047216 eV (77 K) / 0.604736 eV (300 K), floor 1e-13 /s.
- RET PFK decks (not run, 2026-12-03): atlas/RET/SONOS/{300,77}/SONOS_RET_PFK_<T>K.in (atlas/RET/make_ret_pfk.py) = SONOS_RET_P160_<T>K.in with
  only: part-1 nitridecharge + pf.b=1e3 pf.a=1e-5 pf.barrier=Enit-kT ln 1e10 (0.6047357 eV 300 K, 1.0472155 eV 77 K; Eq. 3-590/3-757 unchanged,
  floor 1e-13 /s), sonos.rates on the output before the RETEN save, outputs SONOS_RET_PFK_*. check_deck: same 1 flag as P160 (solve init sonos
  with PF on). P160 run times (.str stamps): part 1 to PGM ~5 min, retention 32 min (300 K) / 41 min (77 K), plus reads.
- RET PFK RESULT (results/atlas/RET_SONOS_PFK/README.md, ATLAS-only, checked; decks = repo, ~42 min each): VT 1e-9 A init/PGM/3e8 s 300 K
  0.2450/3.1906/1.1277, 77 K 0.6523/3.5963/2.4251 V; dVT kept 30.0 vs 60.2 %, Q/Q0 3e8 s 0.349 vs 0.647 (P160 0.271/0.417). Init/PGM reads
  = P160, gm equal. RETEN .str: 300 K row emission = Eq. 3-590 within ~1 % (7e-7..5e-5 /s), 77 K 1e-13 /s (new floor; formula 1e-50..):
  PF kept with its own T dependence. 77 K no blocking-side pile-up (edge row 1.4e14), loss = tunnel-side rows emptied; charge balance with
  the logged tunnel current 1.00-1.08 in every decade (P160 late excess came from the floor). 300 K edge row 35.8 % of the charge; logged
  current vs dQ mismatch after 1e4 s remains (0.26..114), cause not identified.
- RET PFK TANOS/TANS decks (not run, 2026-12-03): atlas/RET/{TANOS,TANS}/{300,77}/<DEV>_RET_PFK_<T>K.in (make_ret_pfk.py; make_ret_sonos.py now takes
  dev, SONOS decks byte-identical) from the team atlas/original_300K/{TANOS,TANS}_Retention.in with the SONOS PFK changes. Extra: team short
  initial save name -> full name (LOADed in part 2); PGM read 1 -> 6 V (team 2 -> 6; team TANOS 300 K PGM VT 2.006 V). check_deck: same 1 flag.
  Untested: NIT.N injection / -160 / 77 K for these stacks in this deck form.
- RET PFK TANOS/TANS RESULT (results/atlas/RET_TANOS_TANS_PFK/README.md, ATLAS-only, checked; decks = repo, 40-68 min each): VT 1e-9 A
  init/PGM/3e8 s: TANOS 300 K 0.4955/2.0739/0.9670, 77 K 0.8490/2.4293/1.8070 (dVT kept 29.9 vs 60.6 %); TANS 300 K 0.4098/1.9882/0.6260,
  77 K 0.7411/2.3202/1.2462 (13.7 vs 32.0 %); Q/Q_PGM 3e8 s TANOS 0.400/0.680, TANS 0.169/0.404. Reads valid (gm equal per T). 300 K row
  emission = Eq. 3-590 within ~1 %, 77 K at the 1e-13 floor; no 77 K pile-up. TANS loses ~10 % before 1 us and 42 % by 1e3 s at both T
  (1 nm oxide). 77 K balance 0.96-1.13; 300 K logged current vs dQ mismatch after 1e4 s in all three devices (cause not identified).
- 300 K PFK mismatch CAUSE (reading, results/atlas/RET_TANOS_TANS_PFK/README.md sec. 6, no new run): in the 3e8 s .str ATLAS's own trap rates
  (int 830 + 832) imply 52-138x the actual last-step charge change at 300 K (77 K 1.02x); logged 2279 = int 830. The 300 K balance leaves 1 as
  e*dt grows past ~0.01 (dt ~0.17 t), as in DIAG_PF6 -> step size, so 300 K Q/VT after ~1e3-1e4 s are step-dependent (direction unknown);
  77 K unaffected (e*dt <= 1e-6). Test not made: 300 K TANOS retention to 3e4 s with dt.max 30 s (~2.3 h).
- DTTEST (not run, 2026-12-03): atlas/RET/TANOS/300/DTTEST/TANOS_RET_DTT_300K.in (make_ret_dttest.py) = TANOS_RET_PFK_300K part 1, retention with
  dt.max 10 s to 3e3 s and 30 s to 3e4 s (only change; same steps as PFK to ~60 s), .str 1e4/3e4 s with sonos.rates, no reads; ~1280 steps
  ~3 h. Pass = balance ~1 in every window and Q(1e4/3e4 s) different from PFK. Full 3e8 s run with such steps: 3e6-1e7 steps (~1-2.6 years),
  impossible -> if confirmed, the 300 K 10-year value needs another method.
- DTTEST RESULT (results/atlas/RET_TANOS_DTT/README.md, ATLAS-only, checked; deck = repo, 2.6 h, 6.5 s/step): step size confirmed as the cause.
  dt.max 10/30 s vs PFK: Q/Q0 1e4 s 0.7578 vs 0.7411, 3e4 s 0.7535 vs 0.7141 (77 K 0.7589) -> ATLAS's default step growth overestimates the
  300 K loss; with small steps 300 K ~ 77 K up to 3e4 s (~88 % of the PFK 3e4 s gap was step error). Balance 3e3-1e4 s 0.94-0.97 (PFK 0.54-0.77),
  1e4-3e4 s 0.64-0.77 at dt 30 s (PFK 0.08-0.22; smaller steps not tested). All ATLAS 300 K retention values after ~1e3 s (SONOS/TANOS/TANS PFK,
  P160, team) are step-dependent; 300 K 3e8 s values unusable; 77 K unaffected. 3e8 s with dt <= 30 s = >= 1e7 steps (>= 2 years): impossible.
- BDFTEST (not run, 2026-12-03): atlas/RET/TANOS/300/BDFTEST/TANOS_RET_BDF{20,80}_300K.in (make_ret_bdf.py) = TANOS_RET_PFK_300K.in with only: retention
  METHOD + ^2ndorder ^tauto (manual: first-order BDF1, A/L-stable; TAUTO not allowed for first order -> SOLVE TSTEP is the fixed step), 146 fixed-step
  SOLVEs 0 -> 1e-6 -> 3e8 s (10 log segments per decade + 3e3/3e4 s, 2 or 8 steps each: 292 / 1168 steps), .str 1e4/3e4 s with sonos.rates, names
  TANOS_RET_BDF<N>_*; part 2 reads unchanged. Question: does BDF1 conserve the trap <-> CB exchange at large e*dt (manual silent on how DYNASONOS
  traps are integrated)? Pass = DTT Q up to 3e4 s, balance ~1 to 3e8 s, BDF20 = BDF80. check_deck: the PFK flag only. Est. 15-35 min / 1-2.3 h.
- BDFTEST RESULT (results/atlas/RET_TANOS_BDF/README.md, ATLAS-only, checked; decks = repo, 44 min / 2.0 h): ^2ndorder (first order) NOT usable.
  Still step-dependent: Q/Q0 3e4 s DTT 0.7535 > BDF80 0.7432 > BDF20 0.7261 > PFK 0.7141 (larger steps -> more loss); 3e8 s BDF20 0.409 vs BDF80 0.464;
  BDF20 gains charge 1e7 -> 1e8 s. Where both schemes are step-converged (< 1e3 s) BDF differs from TR-BDF2 (1e3 s 0.866 vs 0.842). In first-order
  mode the logged tunnel current 2279 is ~1e-31 A/um and the .str trap tunnelling rate 830 is exactly 0 in the interior nitride rows (DTT -3.6e13
  in the 2nd tunnel-side row), while Q still falls. No other DYNASONOS time option in the manual -> 300 K retention beyond ~3e4 s not computable
  in ATLAS in practical time; valid 300 K ATLAS data = DTT to 3e4 s.
- DECISION (user, 2026-12-04): stop the 300 K step work; the presentation uses the PFK decks/results (SONOS/TANOS/TANS, 300/77 K:
  results/atlas/RET_SONOS_PFK, RET_TANOS_TANS_PFK). My advice given: label 300 K values after ~1e3-1e4 s as step-dependent (DTT: 3e4 s 0.7535 vs
  PFK 0.7141, ~88 % of the 3e4 s 77/300 K gap was step error); 77 K values unaffected.
