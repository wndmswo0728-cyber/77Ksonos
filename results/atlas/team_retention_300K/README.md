# Team retention runs, 300 K (uploaded 2026-12-02; ATLAS-only, team decks, checked by me)

Decks (team): SONOS_retention.in, TANOS_Retention.in, TANS_1nm_Retention.in (the SONOS deck in the upload says Nnit=7e19, its outputs are named
nt_5e+19). Form: NIT.N 1e18 then 1e19 in two SOLVE steps (uniform start, netcharge -1.013e-14 C/um; no Program pulse), "models mos srh pf.nitride
temperature=@temp" after CONTACT/METHOD, solve init sonos, lte2step tol.time 1e-4 dt.max 1e7, 0 V to 3e8 s, default 64-bit precision, then
"models srh mos / solve init / solve prev" and a read. 4-6 min each. retention_*.txt = exported netcharge(t) (also TANS, TANS_1.5, SONS_1nm1
without decks).

| | Q/Q0 1e2 s | 1e4 s | 1e6 s | 3e8 s |
|---|---|---|---|---|
| SONOS | 0.974 | 0.703 | 0.392 | 0.279 |
| TANOS | 0.985 | 0.710 | 0.448 | 0.326 |
| TANS 1 nm | 0.680 | 0.468 | 0.300 | 0.179 |
| (txt only) TANS / TANS 1.5 / SONS 1nm1 at 3e8 s | | | | 0.188 / 0.184 / 0.374 |

Checks:
- Charge balance: up to 1e2-1e4 s the charge loss equals the logged tunnel-oxide electron current integral (ratio 0.82-1.00). After ~1e4 s
  the logged current (~1e-20 A/um) is below the electron-RHS residual seen in our runs (~1e-19 A/um) and its integral exceeds the charge
  change 10-3000x -> the late-time currents are not usable for a balance check.
- Our earlier 300 K SONOS retention (make_cryo deck, results/atlas/run3_300K_SONOS_RET: -160 precision, FD/incomplete ionization/cvt in Si,
  same METHOD) agrees to 1e4 s (Q/Q0 0.753 vs 0.703) but not later (3e8 s 0.634 vs 0.279). Cause of the difference not identified
  (candidates: 64-bit precision, the 'mos' model set, Si models).
- Post-retention reads are INVALID in all three decks: netcharge 0 in the read log (plain SOLVE INIT removed the trapped charge) and |Id|
  constant 0.1 A from -1 to 3 V. The TANS PGM read is also invalid (|Id| 3.3e-3 A flat from 2 to 6 V; semiconductor stack read of a charged
  state, cf. TEST C1). Valid reads: SONOS PGM VT(1e-9 A) 3.153 V (init 0.242), TANOS PGM 2.006 V (init 0.492). Use only the Q(t) curves.
