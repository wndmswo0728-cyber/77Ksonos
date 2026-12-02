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
