import sys, glob, numpy as np
rd = lambda p: np.array([[float(x) for x in l.split()[1:]] for l in open(p, errors='ignore') if l.startswith('d ')])
files = dict(zip(sys.argv[1::2], sys.argv[2::2]))
W = [(1e-9, 1e-5), (1e-5, 1e-4), (1e-4, 1e-3), (1e-3, 1e-2), (1e-9, 1e-2)]
print('retained = -dQ / injected (injected = int TunE dt, step-end and trapezoid); negative = net loss of stored charge')
print('run     ' + ''.join(f'| {a:.0e}-{b:.0e} s: inj(C/um) ret(BE) ret(TR) ' for a, b in W))
for tag, p in files.items():
    A = rd(p); t = A[:, 0]
    s = f'{tag:7s} '
    for a, b in W:
        k = (t >= a * 0.999) & (t <= b * 1.001); B = A[k]; tt = B[:, 0]; dt = np.diff(tt)
        be = np.sum(B[1:, 15] * dt); tr = np.sum(0.5 * (B[1:, 15] + B[:-1, 15]) * dt); dQ = B[-1, 19] - B[0, 19]
        s += f'| {be:9.3e} {-dQ/be:+7.3f} {-dQ/tr:+7.3f}            '
    print(s)
