"""Spiral Region solver for the Blue 17x17 sheet (OR-Tools CP-SAT).

Shades an orthogonally connected set of cells invariant under 90-degree
rotation about the center, with the exact same count k of shaded cells in
each of the 24 outlined regions. Tests every k and enumerates all solutions.
"""
import sys
from collections import Counter
from ortools.sat.python import cp_model

# 24 thick-bordered regions (0..23) of the 17x17 Blue grid
REGIONS = [
    [ 0,  1,  1,  1,  1,  1,  2,  2,  2,  2,  3,  3,  3,  3,  3,  4,  4],
    [ 0,  0,  0,  0,  1,  1,  1,  2,  2,  5,  5,  3,  3,  3,  3,  4,  4],
    [ 6,  0,  1,  1,  1,  2,  2,  2,  5,  5,  5,  5,  5,  3,  3,  4,  3],
    [ 6,  1,  1,  1,  2,  2,  2,  5,  5,  5,  5,  5,  7,  3,  3,  4,  3],
    [ 6,  1,  1,  6,  6,  8,  8,  8,  8,  5,  5,  7,  7,  7,  3,  3,  3],
    [ 6,  1,  6,  6,  9,  8, 10, 10,  8, 11,  7,  7,  7,  7, 12,  3,  3],
    [ 6,  6,  6,  9,  9,  8, 10, 10,  8, 11, 11,  7,  7, 12, 12, 12,  3],
    [13, 13, 13, 13,  9,  8, 10, 10,  8, 14, 11, 11, 12, 12, 12, 12, 12],
    [13, 15, 15, 13,  9,  8,  8,  8,  8, 14, 14, 11, 11, 12, 12, 12, 16],
    [13, 15, 15, 13,  9,  8, 17, 17,  8, 14, 14, 14, 11, 11, 12, 16, 16],
    [13, 15, 15, 13,  9,  8, 17, 17,  8, 18, 19, 14, 14, 11, 16, 16, 16],
    [13, 15, 15, 13,  9,  8, 17, 17,  8, 18, 19, 20, 20, 16, 16, 16, 16],
    [13, 13, 13, 13,  9,  8,  8,  8,  8, 18, 19, 19, 20, 20, 16, 16, 16],
    [21, 21, 21, 13,  9, 18, 18, 18, 18, 18, 18, 19, 19, 20, 20, 16, 16],
    [21, 21, 21, 13,  9, 18, 18, 18, 18, 22, 19, 19, 20, 20, 23, 23, 16],
    [21, 21, 21, 13, 22, 18, 18, 18, 22, 22, 22, 19, 19, 20, 20, 23, 23],
    [13, 13, 13, 13, 22, 22, 22, 22, 22, 22, 22, 22, 19, 19, 20, 23, 23],
]

N = len(REGIONS)
CELLS = [(r, c) for r in range(N) for c in range(N)]
D4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
SIZES = Counter(REGIONS[r][c] for r, c in CELLS)


def rot90(p):
    return (p[1], N - 1 - p[0])


def comps(S):
    S = set(S)
    seen = set()
    out = []
    for s in S:
        if s in seen:
            continue
        st = [s]
        seen.add(s)
        comp = []
        while st:
            x = st.pop()
            comp.append(x)
            for dr, dc in D4:
                y = (x[0] + dr, x[1] + dc)
                if y in S and y not in seen:
                    seen.add(y)
                    st.append(y)
        out.append(comp)
    return out


def nbrs(comp):
    cs = set(comp)
    out = set()
    for x in comp:
        for dr, dc in D4:
            y = (x[0] + dr, x[1] + dc)
            if 0 <= y[0] < N and 0 <= y[1] < N and y not in cs:
                out.add(y)
    return out


def solve(k, cap=50):
    m = cp_model.CpModel()
    s = {p: m.NewBoolVar(str(p)) for p in CELLS}
    for p in CELLS:
        m.Add(s[p] == s[rot90(p)])
    for reg in SIZES:
        m.Add(sum(s[p] for p in CELLS if REGIONS[p[0]][p[1]] == reg) == k)

    sol = cp_model.CpSolver()
    sol.parameters.num_workers = 8
    found = []
    while len(found) < cap:
        if sol.Solve(m) not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        sh = [p for p in CELLS if sol.Value(s[p])]
        cs = comps(sh)
        if len(cs) > 1:
            for comp in cs:
                m.Add(sum(s[y] for y in nbrs(comp)) >= 1 - len(comp) + sum(s[x] for x in comp))
            continue
        found.append(sh)
        m.AddBoolOr([s[p].Not() for p in sh] + [s[p] for p in CELLS if p not in set(sh)])
    return found


def score(sh):
    prod = 1
    for comp in comps([p for p in CELLS if p not in set(sh)]):
        prod *= len(comp)
    return prod


if __name__ == "__main__":
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    results = {}
    for k in range(1, min(SIZES.values()) + 1):
        f = solve(k, cap)
        print(f"k={k}: {len(f)} solution(s)" + (" (cap hit)" if len(f) >= cap else ""), flush=True)
        results[k] = f
    best = min(((score(sh), k, sh) for k, f in results.items() for sh in f), default=None)
    if best:
        sc, k, sh = best
        print(f"Unique solution at k={k} ({len(sh)} shaded cells, unshaded area product={sc}):")
        sh_set = set(sh)
        for r in range(N):
            print("".join("#" if (r, c) in sh_set else "." for c in range(N)))
