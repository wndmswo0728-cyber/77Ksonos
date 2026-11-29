# PF loss tests B1 / B3 (F.NITACC), TANOS 300 K, +12 V hold to 10 ms (ATLAS-only, verified)

Decks: atlas/V4/DIAG_PF4/TANOS/300/DIAG_HF4_TANOS_300K_{B1,B3}.in = DIAG_HF PFon (LOAD V4 TANOS 300 K Program state, +12 V,
10 ms) with `f.nitacc=nitacc_B?.lib`: acceptor trap depth 3.0 eV (PF emission off, trap density kept) for
- B1: y < -0.0099 um (the blocking-interface node row, y = -0.0100),
- B3: y < -0.0069 um (5 rows, y = -0.0100 ... -0.00718, gate-side 2.8 nm).

The function was applied (results differ from PFon; the B1 top row and the B3 top rows fill to the trap density).
Logs here; .str (10 us / 1 ms / 10 ms) were analysed from the upload (strlib.py, n k <-> c k+1). Scripts: pf4win.py (charge balance
per time window), pf4prof.py (row profiles), niratio.py (density ratio across the N.I double points), plot_pf4.py (figure).

## Charge balance: retained = -dQ / injected (injected = integral of the tunnelling-insulator electron current)

| run | 1 ns-10 us | 10-100 us | 0.1-1 ms | 1-10 ms | whole hold | Q(10 ms) (C/um) |
|---|---|---|---|---|---|---|
| PF on (DIAG_HF) | -2.39 | -1.81 | -0.04 | +0.006 | -0.009 | -2.092e-14 |
| no emission (DIAG_HF) | +0.99 | +0.96 | +0.97 | +0.99 | +0.98 | -3.814e-14 |
| B1 | -2.16 | -1.22 | +0.11 | +0.002 | +0.003 | -2.266e-14 |
| B3 | -1.16 | +0.13 | +0.88 (0.79 trap.) | +0.77 (0.64 trap.) | +0.77 (0.67 trap.) | -3.978e-14 |

Step-end integration; trapezoid in brackets where it differs by more than 0.02. Negative = the stored charge falls by more
than was injected. Start Q = -2.229e-14 C/um in all runs. Gate-side (blocking) electron current is at most 1 % of the injection.

## Findings

1. **B1 does not stop the loss (L2).** The top row reaches the trap density at about 1 ms (nt 5.0006e19 vs 5e19). From then on,
   the nitride conduction-band current still flows into that node: 1.12e-3 A/cm2 at 10 ms. This equals the injection,
   since the integral of 830 dy = 7.3e15 cm^-2/s = 1.17e-3 A/cm2. At the node:
   - n is 1.5e-10 cm^-3.
   - SONOS.RATES 832 is -5e16 and 830 is -0.05 cm^-3/s, so there is no capture.
   - On the Al2O3 side, Jn is 2.5e-51 A/cm2 and n is 2.6e-41 cm^-3.
   - The gate current is 2.8e-14 A/um and the blocking current 1.0e-13 A/um, against an injection of 1.17e-11 A/um.

   The electrons disappear at the nitride/Al2O3 node. That node has no PF emission and full traps. The interior balance closes:
   injection 7.33e15 = flux into the top node 7.0e15 + integral of 832, 3.2e14 cm^-2/s.
   The earlier conclusion was "PF emission at the blocking-interface N.I nodes". It is wrong.
2. **B3 reduces the loss but does not remove it.** The five non-emitting rows capture the arriving electrons and fill, three of
   them completely by 10 ms. The flux reaching the top node rises as they fill: 1e-6 A/cm2 at 10 us, 3.8e-6 at 1 ms, and
   4.9e-5 at 10 ms. At 10 ms that is half of the 1.0e-4 A/cm2 at the tunnel side. B3 therefore only delays L2. It is not a fix.
3. **Loss in the PF rows themselves (L1).** In the first 10 us the stored charge falls by 2.4x (PF on), 2.2x (B1) and 1.2x (B3)
   the injected charge, while no-emission keeps 0.99. In B3 at 10 us the flux reaching the Al2O3 node is only 1e-6 A/cm2,
   so this early loss happens inside the nitride rows that have PF on.
   In B1 between 1 and 10 ms, the trapped electrons grew by 7e12 cm^-2/s, while the integral of 832 was 3e14 to 1.8e15
   cm^-2/s. So with PF on, the trap occupancy does not follow the net capture that the conduction band loses.
4. **The two N.I interfaces behave differently** (supporting, all 12 .str files). Define
   r = n_nitride / (n_oxide exp(dEc/kT)) at the double points, where dEc = 1.700 eV.
   - Tunnel side (nitride/SiO2): r = 1.00, so the quasi-Fermi level is continuous.
   - Blocking side (nitride/Al2O3): r = 162-201, a jump of 0.13 eV. This holds even without emission, when no current
     reaches that node.
5. **Manual.**
   - DYNASONOS: the current across an N.I double point is modelled as a thermionic current.
   - Convergence (21.5.7-21.5.9): a Newton solve may stop on the X norm alone. Carrier updates are measured relative to
     max(CLIM.DD, n), and below CLIM.DD a "false" solution can occur.
   - The default CLIM.DD for the stack materials is about 3e13 cm^-3. This is inferred from the Si value 4.5e13 and
     CLIMIT 1e4 (Nc Nv)^1/4, because the equation is garbled in the text.
   - The nitride n (1e6-1e11) and the Al2O3 n (1e-41-1e-20) are both below that value.

   This is a hypothesis (the loss may be an unconverged solution). DIAG_PF5 tests it.

Physically expected at +12 V: electrons emitted by PF drift toward the Al2O3 and are re-trapped near it. They cannot cross the
1.7 eV Al2O3 barrier, and gate-side tunnelling is small (blocking current 1e-13 A/um). So the stored charge should be conserved
and its centroid should move toward the gate. The PF runs are not conserving, and the PF-off run conserves (98 %).

Figure: V4_DIAG_PF4.png. Panels:
- (a) stored charge vs time;
- (b) trapped electrons at 10 ms;
- (c) nitride conduction-band electron current at 10 ms. For PF on and B1 it stays at 1.1-1.4e-3 A/cm2 up to the Al2O3 node;
  without emission it falls to 1e-7 A/cm2 before the Al2O3.

## Next (not run): atlas/V4/DIAG_PF5 (make_diag_pf5.py), each = DIAG_HF PFon with one change

| deck | change | question |
|---|---|---|
| DIAG_HF5_TANOS_300K_CX6.in | cx.tol=1e-6 on every METHOD line | does the loss depend on the convergence tolerance? |
| DIAG_HF5_TANOS_300K_NOX.in | ^xnorm on every METHOD line | with convergence by the residual (RHS) only, is the loss gone (false solution) or still there (model) |
| DIAG_HF5_TANOS_300K_INS.in | Al2O3 MATERIAL semiconductor -> insulator | is L2 the Al2O3 double point? (deviates from the manual's DYNASONOS rule; ATLAS may refuse) |
