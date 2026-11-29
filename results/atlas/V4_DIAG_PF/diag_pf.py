import sys, glob, numpy as np
D, R = sys.argv[1], sys.argv[2]
rd = lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p, errors='ignore') if l.startswith('d ')])
for p in glob.glob(f'{D}/DIAG_PF_TANOS_PGM_PFon_*.log')[:1]:
    print([l.strip() for l in open(p, errors='ignore') if l.startswith(('p ', 'Q '))])
on = rd(glob.glob(f'{D}/DIAG_PF_TANOS_PGM_PFon_*.log')[0]); off = rd(glob.glob(f'{D}/DIAG_PF_TANOS_PGM_PFoff_*.log')[0])
v300 = rd(f'{R}/V4_TANOS_300K/TANOS_TRNS_PGM_temp_300.log'); v77 = rd(f'{R}/V4_TANOS_77K/TANOS_TRNS_PGM_temp_77.log')
m = v300[:, 0] <= on[-1, 0] * (1 + 1e-9)
qv = np.interp(on[:, 0], v300[m, 0], v300[m, 13])
print(f'rows on {len(on)} off {len(off)}; t_end {on[-1,0]:.3e} {off[-1,0]:.3e}; PFon netcharge vs V4 300 K max rel diff (t>1ns) {np.max(np.abs(on[on[:,0]>1e-9,19]/qv[on[:,0]>1e-9]-1)):.1e}')
m77 = v77[:, 0] <= 1e-4 * (1 + 1e-9)
print(' time      Q_PFon     Q_PFoff    Q_V4_77K | TunE_on   BlkE_on   TunE_off  BlkE_off | TunH_on BlkH_on | Id_on Is_on Ig_on Isub_on')
for tq in (1e-9, 1e-8, 1e-7, 3e-7, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4):
    f = lambda A, c: np.interp(tq, A[:, 0], A[:, c])
    print(f'{tq:.0e} {f(on,19):10.3e} {f(off,19):10.3e} {np.interp(tq, v77[m77,0], v77[m77,13]):10.3e} | {f(on,15):9.2e} {f(on,16):9.2e} {f(off,15):9.2e} {f(off,16):9.2e} | {f(on,17):8.1e} {f(on,18):8.1e} | {f(on,9):9.2e} {f(on,6):9.2e} {f(on,3):9.2e} {f(on,12):9.2e}')
for name, A in (('PFon', on), ('PFoff', off)):
    tt = A[:, 0]
    I = lambda c: np.concatenate([[0], np.cumsum(0.5 * (A[1:, c] + A[:-1, c]) * np.diff(tt))])
    print(f'{name}: int TunE {I(15)[-1]:.4e}  int BlkE {I(16)[-1]:.4e}  int TunH {I(17)[-1]:.3e}  int BlkH {I(18)[-1]:.3e}  Q(100us) {A[-1,19]:.4e}  TunE-BlkE-(-Q) {I(15)[-1]-I(16)[-1]+A[-1,19]:.3e}')
