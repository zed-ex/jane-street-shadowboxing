"""Fold a polyomino (set of (r, c) cells) onto an a x b x c box surface.

Coordinates are doubled so every face-cell center is an integer point.
A placement maps each grid cell to (p, n, R, D): center, outward normal,
and the 3D directions of grid-right and grid-down.
"""
from itertools import permutations


def add(u, v):
    return (u[0] + v[0], u[1] + v[1], u[2] + v[2])


def neg(u):
    return (-u[0], -u[1], -u[2])


def scl(u, k):
    return (u[0] * k, u[1] * k, u[2] * k)


def cross(u, v):
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def step(state, t_name, dims2):
    p, n, R, D = state
    t = {"R": R, "L": neg(R), "D": D, "U": neg(D)}[t_name]
    q = add(p, scl(t, 2))
    axis = next(i for i in range(3) if t[i] != 0)
    if 0 < q[axis] < dims2[axis]:
        return (q, n, R, D)
    # Cross the edge: move half a cell along t, then half a cell inward
    q = add(add(p, t), neg(n))
    n2 = t
    t2 = neg(n)
    if t_name == "R":
        R2, D2 = t2, D
    elif t_name == "L":
        R2, D2 = neg(t2), D
    elif t_name == "D":
        R2, D2 = R, t2
    else:
        R2, D2 = R, neg(t2)
    return (q, n2, R2, D2)


NB = {"R": (0, 1), "L": (0, -1), "D": (1, 0), "U": (-1, 0)}


def try_fold(cells, dims, start_state):
    dims2 = tuple(2 * d for d in dims)
    start = min(cells)
    assign = {start: start_state}
    stack = [start]
    while stack:
        cur = stack.pop()
        for name, (dr, dc) in NB.items():
            nb = (cur[0] + dr, cur[1] + dc)
            if nb not in cells:
                continue
            st = step(assign[cur], name, dims2)
            if nb in assign:
                if assign[nb][:2] != st[:2] or assign[nb][2:] != st[2:]:
                    return None
            else:
                assign[nb] = st
                stack.append(nb)
    seen = set()
    for st in assign.values():
        key = (st[0], st[1])
        if key in seen:
            return None
        seen.add(key)
    return assign


def start_states(dims):
    a, b, _ = dims
    n = (0, 0, -1)
    axes = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]
    for R in axes:
        for D in axes:
            if cross(R, D) == (0, 0, 0):
                continue
            for x in range(a):
                for y in range(b):
                    yield ((2 * x + 1, 2 * y + 1, 0), n, R, D)


def all_folds(cells):
    cells = set(cells)
    k = len(cells)
    out = []
    for a in range(1, 40):
        for b in range(a, 40):
            if 2 * a * b > k:
                break
            if (k - 2 * a * b) % (2 * (a + b)) == 0:
                c = (k - 2 * a * b) // (2 * (a + b))
                if c >= b:
                    for dims in set(permutations((a, b, c))):
                        for s in start_states(dims):
                            f = try_fold(cells, dims, s)
                            if f:
                                out.append((dims, f))
    return out
