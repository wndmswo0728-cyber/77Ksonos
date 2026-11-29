import sys, glob, numpy as np
sys.path.insert(0, sys.argv[1])
from strlib import load
D = sys.argv[2]
q = 1.602176634e-19
def tri_integrals(f):
    # integrate nt (169) and pt (168) over the nitride region with the mesh triangles ('t' lines)
    codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
    tris = []
    for l in open(f, errors='ignore'):
        if l.startswith('t '):
            a = l.split(); tris.append([int(a[1]), int(a[2]), int(a[3]), int(a[4])])
    return codes, A, ix, tris
for tag in ('PFon', 'PFoff'):
    for tt in ('1us', '100us'):
        f = glob.glob(f'{D}/DIAG_PF_TANOS_PGM{tt}_{tag}_*.str')[0]
        codes, A, ix = load(f)[0], load(f)[1], None
        codes, A = load(f); ix = {c: 3 + i for i, c in enumerate(codes)}
        N = A[A[:, ix[513]] == 4]
        # integrate on the x-y grid: unique x and y in the nitride
        xs = np.unique(N[:, 0]); ys = np.unique(N[:, 1])
        def grid(c):
            G = np.full((len(ys), len(xs)), np.nan)
            for r in N:
                G[np.searchsorted(ys, r[1]), np.searchsorted(xs, r[0])] = r[ix[c]]
            return G
        res = {}
        for c in (169, 168):
            G = grid(c)
            if np.isnan(G).any():
                G = np.where(np.isnan(G), 0, G)
            res[c] = np.trapezoid(np.trapezoid(G, ys * 1e-4, axis=0), xs * 1e-4)   # per cm of width (cm^-1)
        ne, nh = res[169], res[168]
        print(f'{tag:5s} {tt:5s}: trapped e {ne*q*1e-4:.4e} C/um, trapped h {nh*q*1e-4:.4e} C/um, net (h-e) {(nh-ne)*q*1e-4:.4e} C/um;  grid {len(xs)}x{len(ys)}')
