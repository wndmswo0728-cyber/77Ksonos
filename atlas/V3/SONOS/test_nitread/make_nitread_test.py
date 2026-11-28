"""Write the NIT.N read test decks (static read of a Program/Erase state rebuilt with SOLVE NIT.N/NIT.P).

Idea: the original read is a static read with the trapped charge held fixed. At 77 K the static read of a state
loaded right after the Program/Erase transient failed, while static reads of charge put in with SOLVE NIT.N worked
(make_cryo retention decks). Here the trapped charge of a saved Program/Erase state (.str) is copied row by row
(15 nitride rows x 3 x-boxes: left gate-edge column, interior, right gate-edge column) into a fresh device with
SOLVE NIT.N / NIT.P, and the device is then read statically. Each box is set in 4 passes (25, 50, 75, 100 %),
because SOLVE NIT.N overwrites the value inside its box (measured earlier) and large single steps failed at 77 K.

Test 1 (300 K): PGM and ERS of the original 300 K run; must reproduce the original static reads
(1e-9 A VT 3.0679 V PGM, 1.3146 V ERS; netcharge -8.3566e-15 / -3.2081e-15 C/um).
Test 2 (77 K): ERS of the 77 K run (77fix); the open question is whether the static read works at all.

Usage: python3 make_nitread_test.py <V3 SONOS 300K deck> <V3 SONOS 77K deck> <300K PGM .str> <300K ERS .str> <77K ERS .str>
"""
import sys

import numpy as np


def read_str(path):
    C, N, codes = {}, {}, None
    for line in open(path, errors='ignore'):
        if line.startswith('c '):
            p = line.split()
            C[int(p[1])] = (float(p[2]), float(p[3]))
        elif line.startswith('s '):
            codes = [int(x) for x in line.split()[2:]]
        elif line.startswith('n '):
            p = line.split()
            N.setdefault(int(p[1]), {})[int(p[2])] = [float(x) for x in p[3:]]
    return C, N, codes


def boxes(path):
    """Rows of the nitride (material code 2) with left-edge / interior / right-edge values of nt (169) and pt (168)."""
    C, N, codes = read_str(path)
    ix = {c: i for i, c in enumerate(codes)}
    nodes = [k for k in N if 2 in N[k]]
    xs = np.array(sorted({round(C[k][0], 5) for k in nodes}))
    ys = np.array(sorted({round(C[k][1], 5) for k in nodes}))
    x0, x1 = xs[0], xs[-1]
    out = []
    for j, y in enumerate(ys):
        row = [k for k in nodes if round(C[k][1], 5) == y]
        x = np.array([C[k][0] for k in row])
        nt = np.array([N[k][2][ix[169]] for k in row])
        pt = np.array([N[k][2][ix[168]] for k in row])
        lo = (ys[j - 1] + y) / 2 if j else y - 0.0003
        hi = (ys[j + 1] + y) / 2 if j + 1 < len(ys) else y + 0.0002
        inner = (x > x0 + 1e-4) & (x < x1 - 1e-4)
        dx = (xs[1] - xs[0]) / 2
        parts = [(x0 - 0.01, x0 + dx, nt[np.argmin(x)], pt[np.argmin(x)]),
                 (x0 + dx, x1 - dx, nt[inner].mean(), pt[inner].mean()),
                 (x1 - dx, x1 + 0.01, nt[np.argmax(x)], pt[np.argmax(x)])]
        for xa, xb, n, p in parts:
            out.append((xa, xb, lo, hi, n, p))
    return out


def header(deck, temp):
    lines = open(deck).read().split('\n')
    k = next(i for i, l in enumerate(lines) if l.startswith('probe name=netcharge'))
    h = '\n'.join(lines[:k + 1]) + '\n'
    assert f'\nset temp={temp}\n' in h
    return h


def section(label, temp, src, bx, vup, vdn):
    s = [f'\n######## {label} at {temp} K: trapped charge of {src} copied with SOLVE NIT.N/NIT.P, then a static read ####',
         'models srh ^pf.nitride temperature=@temp',
         'solve init', 'solve prev',
         f'log outf=NITREAD_{label}_T{temp}K_inject.log']
    for f in (0.25, 0.5, 0.75, 1.0):
        s.append(f'# pass {int(f * 100)} %')
        for xa, xb, lo, hi, n, p in bx:
            hole = f' nit.p={f * p:.4e}' if p > 1e10 else ''
            s.append(f'solve nit.n={f * n:.4e}{hole} nit.xmin={xa:.4f} nit.xmax={xb:.4f} nit.ymin={lo:.5f} nit.ymax={hi:.5f}')
    s += ['log off',
          f'save outf=NITREAD_{label}_T{temp}K_0V.str',
          '# read: same at both temperatures (small drain steps: one 0.1 V step diverges at 77 K; up from 0 V, then',
          '# the negative branch from the saved 0 V state, as the make_cryo reads that worked at 77 K)',
          'solve vdrain=0.0001', 'solve vdrain=0.001',
          'solve name=drain vstep=0.001 vfinal=0.01', 'solve name=drain vstep=0.005 vfinal=0.1',
          f'save outf=NITREAD_{label}_T{temp}K_rd0.str',
          f'log outf=NITREAD_{label}_T{temp}K_IdVg.log',
          f'solve vcgate=0 vstep=0.1 name=cgate vfinal={vup}',
          'log off']
    if vdn is not None:
        s += [f'load infile=NITREAD_{label}_T{temp}K_rd0.str master',
              f'log outf=NITREAD_{label}_T{temp}K_IdVg_neg.log',
              f'solve vcgate=0 vstep=-0.1 name=cgate vfinal={vdn}',
              'log off']
    return '\n'.join(s) + '\n'


def main():
    d300, d77, pgm300, ers300, ers77 = sys.argv[1:6]
    h300, h77 = header(d300, 300), header(d77, 77)
    t = ('# TEST NITREAD 300 K: original 300 K PGM and ERS states (tscan/300, 2026-11-25) rebuilt with NIT.N and read\n'
         '# statically. Must match the original static reads. Two ATLAS runs in one deck (go atlas twice).\n')
    deck300 = t + h300 + section('PGM', 300, 'tscan/300 SONOS_PGM .str', boxes(pgm300), 8, None) + 'quit\n\n' \
        + h300 + section('ERS', 300, 'tscan/300 SONOS_ERS .str', boxes(ers300), 7, -2) + 'quit\n'
    t = '# TEST NITREAD 77 K: 77 K ERS state (77fix run) rebuilt with NIT.N and read statically.\n'
    deck77 = t + h77 + section('ERS', 77, '77fix SONOS_ERS .str', boxes(ers77), 7, -2) + 'quit\n'
    open('TEST_NITREAD_300K.in', 'w').write(deck300)
    open('TEST_NITREAD_ERS_77K.in', 'w').write(deck77)


if __name__ == '__main__':
    main()
