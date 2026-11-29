# PF loss tests CX6 / NOX / INS, TANOS 300 K, +12 V hold to 10 ms (ATLAS-only)

Decks: atlas/V4/DIAG_PF5/TANOS/300/DIAG_HF5_TANOS_300K_{CX6,NOX,INS}.in. Each is DIAG_HF PFon with one change.
Reference: DIAG_HF PFon, Q(10 ms) = -2.09198e-14 C/um; retained = -dQ / injected = -0.009.

| test | change | result | status |
|---|---|---|---|
| CX6 | cx.tol 1e-4 -> 1e-6 on every METHOD | equal to PFon: Q(10 ms) -2.09198e-14; window balances equal to 3 digits; nitride nt / n / Jn / 832 / psi within 6e-6 relative | verified |
| INS | Al2O3 MATERIAL insulator | Q(10 ms) -2.09204e-14 (PFon -2.09198e-14); window balances equal to 3 digits; nitride fields within 1e-2. The class change was applied: Al2O3 carrier fields are 0 in the .str. The top nitride node still takes in 1.413e-3 A/cm2 and loses it | verified |
| NOX | ^xnorm (RHS-only convergence) | aborted at the first time step after LOAD (t 5.9e-26 s, "Cannot reduce time step"); empty log | failed, no result |

NOX convergence printout (user paste):
- The hole-continuity RHS stays at 10^-16.98 = 1.05e-17 A/m in every iteration. The criterion is CR.TOL = 5e-18 (10^-17.3).
- The electron-continuity RHS is 10^-27..10^-29 and the potential RHS 10^-41.
- The x updates are 1e-34..1e-39.

So the hole equation has a residual floor just above the default criterion from the start. This happens before any electron
reaches the Al2O3 interface, so it says nothing about the loss. NOX2 (^xnorm cr.tol=1e-16, not run) sets the criterion above
that floor. It is still about 9 orders below the electron flux lost at one top nitride node (1.4e-3 A/cm2 x 0.05 um ~ 7e-7 A/m).

## Reading
- **Not the X-norm tolerance.** With 100x tighter concentration updates the result is the same to 6 digits.
- **Not the Al2O3 carrier equation.** With Al2O3 as an insulator (no carriers, no thermionic partner) the nitride/Al2O3 node
  still loses the electrons that reach it.
- Earlier tests already excluded these:
  - gate-side tunnelling (heavyGate);
  - the PF barrier parameter (pfbar);
  - PF emission at the top row (B1);
  - the top-5-row PF (B3: delayed, not removed).

What remains: the loss is in the DYNASONOS + PF.NITRIDE transient equations of the nitride itself:
- L1: trap occupancy does not follow the conduction-band capture/emission in rows with PF on;
- L2: electron flux into the blocking-interface nitride node disappears.

Without emission (^pf.nitride, tau removed) the same run conserves 98 %. NOX2 is the last convergence check: if it converges
with the same loss, the equations themselves lose the electrons.

## NOX2 (^xnorm cr.tol=1e-16): failed the same way (user paste of the ATLAS output, 2026-11-30)
- Aborted at the first time step after LOAD ("Cannot reduce time step", 16.6 min).
- The printed criterion row still shows the continuity RHS criterion as -17.3 (= 5e-18). So the cr.tol=1e-16 on the METHOD lines
  did not change the criterion used. The cause is not identified; the parameter name in the manual is CR.TOLER, alias CR.TOL.
- The numbers equal the NOX run to the last step: p rhs 10^-16.98 in every iteration, n rhs 10^-26.8 .. 10^-31.
- The RHS-only route is therefore not usable here: the hole equation has a 1.05e-17 A/m residual from t = 0.

Cheaper check without a new run: the default runs (PFon, CX6) print the electron-continuity RHS (n rhs column) at every Newton
iteration.
- If the converged iterations after ~1e-4 s show n rhs below 5e-18 A/m, the discretised electron equation is balanced to
  < 5e-18 A/m. The ~7e-7 A/m per node that disappears at the top nitride node is then a term inside the equations ATLAS solves,
  not a convergence residual.
