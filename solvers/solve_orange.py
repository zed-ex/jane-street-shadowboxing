"""Shut the Box solver for the Orange 16x16 sheet (OR-Tools CP-SAT).

Encodes the arrow clues and king's-move counts eagerly, then adds lazy cuts
for connectivity, interior holes, and 3D foldability until all valid boxes
are exhausted.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortools.sat.python import cp_model
from orange_grid import N, ARROWS, NUMS
from fold import all_folds

DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
CELLS = [(r, c) for r in range(N) for c in range(N)]


def inb(r, c):
    return 0 <= r < N and 0 <= c < N


def ray(p, d):
    dr, dc = DIRS[d]
    r, c = p
    out = []
    while True:
        r += dr
        c += dc
        if not inb(r, c):
            return out
        out.append((r, c))


def comps(S):
    S = set(S)
    seen = set()
    out = []
    for s in S:
        if s in seen:
            continue
        stack = [s]
        seen.add(s)
        comp = []
        while stack:
            x = stack.pop()
            comp.append(x)
            for dr, dc in DIRS.values():
                y = (x[0] + dr, x[1] + dc)
                if y in S and y not in seen:
                    seen.add(y)
                    stack.append(y)
        out.append(comp)
    return out


def nbrs(comp):
    cs = set(comp)
    out = set()
    for x in comp:
        for dr, dc in DIRS.values():
            y = (x[0] + dr, x[1] + dc)
            if inb(*y) and y not in cs:
                out.add(y)
    return out


def main():
    m = cp_model.CpModel()
    b = {p: m.NewBoolVar(f"b{p}") for p in CELLS}

    for p in ARROWS:
        m.Add(b[p] == 0)
    for p in NUMS:
        m.Add(b[p] == 1)

    for (r, c), (_, v) in NUMS.items():
        m.Add(
            sum(
                b[(r + dr, c + dc)]
                for dr in (-1, 0, 1)
                for dc in (-1, 0, 1)
                if inb(r + dr, c + dc)
            )
            == v
        )

    for p, ds in ARROWS.items():
        rays = {d: ray(p, d) for d in DIRS}
        kmax = min(len(rays[d]) for d in ds)
        ks = [m.NewBoolVar("") for _ in range(kmax)]
        m.AddExactlyOne(ks)
        for k in range(1, kmax + 1):
            y = ks[k - 1]
            for d in DIRS:
                rr = rays[d]
                for i in range(min(k, len(rr))):
                    if d in ds and i == k - 1:
                        m.Add(b[rr[i]] == 1).OnlyEnforceIf(y)
                    else:
                        m.Add(b[rr[i]] == 0).OnlyEnforceIf(y)

    sizes = sorted(
        {
            2 * (a * bb + bb * cc + cc * a)
            for a in range(1, 17)
            for bb in range(a, 17)
            for cc in range(bb, 17)
            if 2 * (a * bb + bb * cc + cc * a) <= N * N
        }
    )
    tot = m.NewIntVarFromDomain(cp_model.Domain.FromValues(sizes), "tot")
    m.Add(sum(b.values()) == tot)

    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 8
    it = 0
    found = 0
    while True:
        it += 1
        st = solver.Solve(m)
        if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            print(f"Search exhausted after {it} iterations; total solutions: {found}")
            break
        box = [p for p in CELLS if solver.Value(b[p])]
        cuts = 0
        bc = comps(box)
        if len(bc) > 1:
            for comp in bc:
                m.Add(sum(b[y] for y in nbrs(comp)) >= 1 - len(comp) + sum(b[x] for x in comp))
                cuts += 1
        box_set = set(box)
        holes = [
            h
            for h in comps([p for p in CELLS if p not in box_set])
            if not any(x[0] in (0, N - 1) or x[1] in (0, N - 1) for x in h)
        ]
        for h in holes:
            m.Add(sum(b[x] for x in h) + sum(1 - b[y] for y in nbrs(h)) >= 1)
            cuts += 1
        if cuts == 0:
            folds = all_folds(box)
            good = []
            for dims, f in folds:
                circ = [p for p, (k, _) in NUMS.items() if k == "ci"]
                sq = [p for p, (k, _) in NUMS.items() if k == "sq"]
                pos = {p: f[p] for p in circ + sq}
                ok = True
                for p in circ:
                    q, n = pos[p][0], pos[p][1]
                    ax = next(i for i in range(3) if n[i])
                    want = list(q)
                    want[ax] = 2 * dims[ax] - q[ax]
                    want = tuple(want)
                    if not any(pos[o][0] == want for o in circ if o != p):
                        ok = False
                for p in sq:
                    q, n = pos[p][0], pos[p][1]
                    if not any(
                        pos[o][1] == n and sum(abs(q[i] - pos[o][0][i]) for i in range(3)) == 2
                        for o in sq
                        if o != p
                    ):
                        ok = False
                if ok:
                    good.append((dims, f))
            if good:
                found += 1
                dims_str = sorted({tuple(sorted(d)) for d, _ in good})
                print(f"Solution #{found} after {it} iterations ({len(box)} cells, box dims={dims_str}):", flush=True)
                for r in range(N):
                    print("".join("#" if (r, c) in box_set else ("+" if (r, c) in ARROWS else ".") for c in range(N)), flush=True)
            m.AddBoolOr([b[p].Not() for p in box] + [b[p] for p in CELLS if p not in box_set])
        if it > 20000:
            print("Reached iteration limit")
            break


if __name__ == "__main__":
    main()
