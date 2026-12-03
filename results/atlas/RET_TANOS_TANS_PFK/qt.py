"""Q(t)/Q0 of the PFK retention runs for SONOS/TANOS/TANS at 300/77 K, plus the team runs (no PFK) for comparison.
PFK: Q0 = netcharge of the PGM read (state before the retention; TANS loses ~10 % before the first logged step at 1 us).
team: Q0 = first logged row (as in team_retention_*/README.md).
python3 -I qt.py <folder with <DEV>/<T>/ PFK run outputs> <results/atlas folder (team_retention_300K, team_retention_77K)>"""
import sys, glob, os, numpy as np
B, A0 = sys.argv[1], sys.argv[2]
def log(p):
    cols = None; rows = []
    for l in open(p, errors='ignore'):
        if l.startswith('p '): cols = [int(x) for x in l.split()[2:]]
        elif l.startswith('d '): rows.append([float(x) for x in l.split()[1:]])
    return cols, np.array(rows)
TEAM = {(300, 'SONOS'): 'team_retention_300K/TRNS_SONOS_RETENTION.log', (300, 'TANOS'): 'team_retention_300K/TRNS_TANOS_RETENTION.log',
        (300, 'TANS'): 'team_retention_300K/TRNS_TANS_retention_1nm.log', (77, 'SONOS'): 'team_retention_77K/TRNS_SONOS_77K.log',
        (77, 'TANOS'): 'team_retention_77K/TRNS_TANOS_77K.log', (77, 'TANS'): 'team_retention_77K/TRNS_TANS_1nm_77K.log'}
res = {}
for dev in ('SONOS', 'TANOS', 'TANS'):
    for T in (300, 77):
        for src, p in (('PFK', glob.glob(os.path.join(B, dev, str(T), '*_TRNS_Retention_nt_*.log'))[0]), ('team', os.path.join(A0, TEAM[(T, dev)]))):
            c, A = log(p); t = A[:, 0]; Q = A[:, c.index(3000)]
            q0 = Q[0]
            if src == 'PFK':
                cp, P = log(glob.glob(os.path.join(B, dev, str(T), '*_PGM_nt_*.log'))[0]); q0 = P[0, cp.index(3000)]
            res[(dev, T, src)] = (t, Q / q0)
            print(f'{dev:5s} {T:3d} {src:4s} steps {len(t):4d} t_end {t[-1]:.3e} Q0 {q0:.6e} Q(first row) {Q[0]:.6e} Qend {Q[-1]:.6e}')
keys = [(d, T, s) for d in ('SONOS', 'TANOS', 'TANS') for s in ('PFK', 'team') for T in (300, 77)]
print('Q/Q0      ' + ' '.join(f'{d[:5]}{T:>3d}{s[0]}' for d, T, s in keys))
for tt in (1e-6, 1e-3, 1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 3e8):
    out = []
    for k in keys:
        t, Q = res[k]
        out.append(np.interp(np.log(tt), np.log(t), Q) if tt <= t[-1] * (1 + 1e-9) else np.nan)
    print(f't {tt:7.0e} ' + ' '.join(f'{x:9.4f}' for x in out))
