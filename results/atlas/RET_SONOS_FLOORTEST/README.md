# FLOORTEST 77 K SONOS retention to 1 s (ATLAS-only, checked)

Decks: `atlas/RET/SONOS/77/FLOORTEST/SONOS_FLT_{PFtau,PF,noPF}_77K.in` (uploaded decks = repo decks, `diff` empty).
Same part 1 as `SONOS_RET_P160_77K.in` (-160, 77 K, NIT.N 66 steps); retention at 0 V to 1 s, .str at 1 ms and 1 s with `sonos.rates`.

| run | tau.n/tau.p | pf.nitride in retention |
|---|---|---|
| PFtau | 1e-4 s | on (= RET deck) |
| PF | removed | on |
| noPF | removed | off |

Logs here (renamed): `SONOS_FLT_<run>_TRNS_Retention_77K.log`. The .str files are not in the repo (user upload `test1.zip`,
folders 1/2/3). Scripts (`qt.py`, `rows.py`, `dnt.py`, `strlib.py`) read that upload layout:
`python3 -I qt.py <upload>/test1 results/atlas/RET_SONOS_P160`, `python3 -I rows.py <upload>/test1 <dir with strlib.py>`, same for `dnt.py`.

## 1. tau has no effect when pf.nitride is on
PFtau and PF are identical: log data lines identical, RET1ms/RET1s .str identical apart from the header date (all fields, all nodes).
This repeats diag R2a/R2b. Removing tau does not remove the emission floor.

## 2. The floor comes with pf.nitride
At every nitride row (x = 1.5 um) the free electron density n with PF on is 1.000e27 times the value with PF off
(PF ~1.2e2..4.4e2 cm^-3, noPF ~1e-25 cm^-3); SONOS.RATES 832 and the blocking-oxide electron current scale by the same factor.

Trapped electrons, change 1 ms -> 1 s (cm^-3):

| y (um) | nt(1 ms) | PF | noPF | |E| MV/cm |
|---|---|---|---|---|
| -0.01200 (blocking-side edge row) | 4.7e12 | +4.70e15 | +4.7e-12 | 0.91 |
| -0.01069 | 1.0e19 | -5.5e13 | 0 | 0.70 |
| -0.00944 | 1.0e19 | -2.8e14 | 0 | 0.40 |
| -0.00824 | 1.0e19 | -1.38e15 | 0 | 0.11 |
| -0.00711 | 1.0e19 | -2.93e15 | -9e10 | 0.16 |
| -0.00603 | 1.0e19 | -1.27e16 | -1.21e16 | 0.42 |
| -0.00500 (tunnel-side edge row) | 8.9e18 | -8.94e18 | -8.94e18 | 0.50 |

- With PF off the interior rows do not change and the blocking-side edge row stays empty.
- With PF on the interior rows lose electrons at a net rate (PF - noPF) of 5.5e-6, 2.8e-5, 1.4e-4, 2.9e-4, 6.7e-5 /s; per row the
  change equals SONOS.RATES 832 x 1 s. Integrated (row widths 0.5-1.3 nm): interior -5.98e8 cm^-2, blocking-side edge row +3.09e8,
  the rest (-2.86e8) leaves by tunnelling to the channel (tunnel-current integral difference PF - noPF 4.3e-19 C/um = 2.7e8 cm^-2).
- PF formula (Eq. 3-590) at 77 K and these fields: ~1e-58 /s (RET_SONOS_P160 sec. 7). The net rates above are 50+ orders larger, so they
  are not PF physics: this is the emission floor of RET_SONOS_P160 sec. 7-8, now shown to be switched by pf.nitride and not by tau.

## 3. Effect on the charge up to 1 s is small
Q(t)/Q(1 us): PFtau = PF = 0.991697 (1 ms), 0.920730 (1 s); noPF 0.991697, 0.920775; P160 RET run 0.920729.
The first second is dominated by tunnelling out of the tunnel-side edge row (identical with and without PF). The floor moves charge
(interior -> blocking-side edge row) instead of removing it; in the full 3e8 s runs this is the edge-row pile-up that carries the
77 K retention advantage (RET_SONOS_P160 sec. 6).

## Consequence
With pf.nitride on (required: PF is the temperature-dependent mechanism to be shown) the floor stays in ATLAS 5.36.0.R; tau and
pf.barrier (DIAG_HF6 PFB3, earlier) do not switch it. Earlier analysis (RET_SONOS_P160 sec. 7-8) put the same floor above the PF
formula value at 300 K too, so the PF-on retention runs do not isolate the PF temperature dependence. Not yet tested: a floor-only
control (pf.nitride with pf.barrier far above Enit) at 300 K and 77 K to separate the PF part from the floor part.

## 4. Size of the floor: exactly 1.000e-3 /s (fit.py)
Fit per file of SONOS.RATES 832 = k * sigma*v_mine*n*(Nt-nt) - e*nt over the interior rows (sigma 1e-14, v_mine = sqrt(3kT/m0)):
PF RET1s k = 13.589, e = 1.0000e-3 /s (every row 1.0000e-3..1.0001e-3, misfit 7e-5); PF RET1ms k = 13.573, e = 0.9990e-3.
k agrees with the independent TANOS 300 K calibration (DIAG_SINK TAU, 13.6). PF formula (Eq. 3-590) at these rows: ~1e-58 /s.
1.000e-3 = PF.B (1e13) x 1e-16: a lower limit of the exponential near 1e-16 fits, not checked (test: change PF.B only).
Manual Eq. 3-590 and Table 3-136 (PF.A, PF.B, PF.BARRIER) state no lower limit. The steady-state ohmic term (Eq. 3-757,
PF.A exp(-PF.BARRIER/kT)) is temperature-dependent, so it is not this floor.
At 300 K Eq. 3-590 exceeds 1e-3 only above ~0.8 MV/cm (1.2 eV, eps 7.5); retention fields are 0.05-0.9 MV/cm, so most of the nitride
sits at the same 1e-3 /s at 300 K and 77 K.

## 5. Why the electrons go to the blocking side (ec.py, ec0.py, fd.py; P160 .str)
- Uncharged device at 0 V (initial .str): nitride Ec falls toward the blocking side by 149 meV (77 K) / 137 meV (300 K), |E| ~0.2 MV/cm
  (n+ poly gate 4.05 eV vs p-Si 1e17: my estimate of the flat-band voltage is about -1 V, so 0 V acts like ~+1 V on the stack).
- PGM state (start of retention): the trapped electrons add a hump; Ec maximum at y -0.00711, 0.24 eV above the blocking edge and
  0.074-0.077 eV above the tunnel edge; 75 % of the trapped charge lies on the blocking side of the maximum.
- Emitted electrons drift in the nitride CB down the Ec slope (manual Fig. 3-14 process D). Tunnel side: they tunnel to Si (loss).
  Blocking side: blocking-oxide electron current ~1e-38 A/um (FLOORTEST), so they are recaptured in the edge row.
  1 s at 77 K: interior net loss 5.98e8 cm^-2 = edge row +3.09e8 + tunnel-out 2.7e8 (sec. 2).
- 3e8 s (RETEN): the hump is gone; Ec falls monotonically toward the blocking edge (77 K 57 meV, 300 K 106 meV over the nitride).
- The trap occupancy follows one Fermi level, Ec + kT ln(nt/(Nt-nt)) = const, over the blocking-side rows (77 K: 5 rows within 1.4 meV;
  300 K: 4 rows within 14 meV), dropping only near the tunnel side (sink): the floor emission has brought the trapped electrons into
  thermal equilibrium with the nitride CB.
- So nt/(Nt-nt) ~ exp(-dEc/kT). Edge row to the row next to the tunnel side: 77 K 51 meV = 7.8 kT, 300 K 97 meV = 3.7 kT. At 77 K the
  electrons are confined to the blocking edge more strongly; at 300 K more stay near the tunnel side, where they leak out.
  Reading (consistent with the data, no dedicated test): in these runs the 77 K retention advantage comes from kT in this
  distribution, driven by the T-independent 1e-3 /s floor, not from suppressed PF emission.

## 6. PFB10: the floor is proportional to PF.B (cmp4.py, fit.py; upload test2.zip)
`SONOS_FLT_PFB10_77K.in` = PF deck + pf.b=1e10 (only change). initial/PGM .str identical to the PF run (PF.B acts only in the retention).
- Emission fit: 0.99996e-6 /s at 1 s, 0.9990e-6 at 1 ms (PF: 1.0000e-3 / 0.9990e-3), same k 13.588 -> the floor is PF.B x 1e-16.
- Nitride free electrons, 832 and the blocking-side edge-row gain are exactly 1/1000 of the PF run in every row (edge row 1 s:
  +4.7e12 vs +4.7e15 cm^-3).
- Q(t)/Q0 = noPF to 6 digits (1 s: 0.920775; PF 0.920730); tunnel current at 1 s -1.920e-18 (noPF -1.919e-18, PF -2.359e-18).
Consequence: PF can stay. Lowering PF.B by K and PF.BARRIER by kT ln K at each temperature leaves Eq. 3-590 unchanged and lowers the floor
by K (also PF.A by K, so that the steady-state Eq. 3-757, used in the static `solve init sonos` with PF on, is unchanged too).
K = 1e10: pf.b 1e3, pf.a 1e-5, pf.barrier 1.0472155 eV (77 K) / 0.6047357 eV (300 K) (k_B CODATA; earlier 1.047216 / 0.604736,
< 1e-6 eV apart); floor 1e-13 /s (x 3e8 s = 3e-5). Decks: atlas/RET/SONOS/{300,77}/SONOS_RET_PFK_<T>K.in (make_ret_pfk.py), not run yet.
