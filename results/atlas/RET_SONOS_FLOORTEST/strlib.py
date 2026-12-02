import numpy as np
def load(p):
    C, codes, rows = {}, None, []
    for l in open(p, errors='ignore'):
        if l.startswith('c '):
            a = l.split(); C[int(a[1])] = (float(a[2]), float(a[3]))
        elif l.startswith('s '): codes = [int(x) for x in l.split()[2:]]
        elif l.startswith('n '):
            a = l.split(); k = int(a[1])
            rows.append([C[k + 1][0], C[k + 1][1], int(a[2])] + [float(x) for x in a[3:]])
    return codes, np.array(rows)
def at(codes, A, x, y, mat):
    m = A[:, 2] == mat
    B = A[m]; d = (B[:, 0] - x) ** 2 + (B[:, 1] - y) ** 2
    return B[np.argmin(d)]
