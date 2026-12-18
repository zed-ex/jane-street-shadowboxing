"""It's Symmetric 2 solver for the Green 13x13 sheet (OR-Tools CP-SAT).

Shades an orthogonally connected set of cells that is symmetric under some
non-trivial rotation or reflection. Every numbered cell is shaded and equals
the product of the non-zero counts of shaded cells visible in the four
cardinal directions (excluding the cell itself).
"""
import itertools
from ortools.sat.python import cp_model

N = 13
CLUES = {
    (0, 2): 30, (0, 5): 21,
    (1, 1): 3,
    (2, 1): 1, (2, 7): 75, (2, 10): 84,
    (3, 2): 6, (3, 11): 2,
    (4, 8): 2,
    (5, 3): 10, (5, 10): 24,
    (6, 3): 12, (6, 6): 4, (6, 9): 4,
    (7, 2): 2, (7, 9): 5,
    (8, 4): 12,
    (9, 1): 45, (9, 10): 7,
    (10, 2): 7, (10, 5): 16, (10, 11): 2,
    (11, 11): 4,
    (12, 7): 72, (12, 10): 9,
}

CELLS = [(r, c) for r in range(N) for c in range(N)]
D4 = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def inb(r, c):
    return 0 <= r < N and 0 <= c < N


def comps(S):
    S = set(S)
    seen = set()
    out = []
    for x0 in S:
        if x0 in seen:
            continue
        st = [x0]
        seen.add(x0)
        comp = []
        while st:
            x = st.pop()
            comp.append(x)
            for dr, dc in D4.values():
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
        for dr, dc in D4.values():
            y = (x[0] + dr, x[1] + dc)
            if inb(*y) and y not in cs:
                out.add(y)
    return out


def main():
    m = cp_model.CpModel()
    s = {p: m.NewBoolVar(str(p)) for p in CELLS}
    for p in CLUES:
        m.Add(s[p] == 1)

    # Visibility-product clues
    for p, v in CLUES.items():
        cnt = {}
        for d, (dr, dc) in D4.items():
            ray = []
            r, c = p
            while inb(r + dr, c + dc):
                r += dr
                c += dc
                ray.append((r, c))
            x = m.NewIntVar(0, len(ray), "")
            ys = [m.NewBoolVar("") for _ in range(len(ray) + 1)]
            m.AddExactlyOne(ys)
            m.Add(x == sum(k * ys[k] for k in range(len(ray) + 1)))
            for k, y in enumerate(ys):
                for i in range(k):
                    m.Add(s[ray[i]] == 1).OnlyEnforceIf(y)
                if k < len(ray):
                    m.Add(s[ray[k]] == 0).OnlyEnforceIf(y)
            cnt[d] = (x, len(ray))
        allowed = []
        for t in itertools.product(*[range(cnt[d][1] + 1) for d in "UDLR"]):
            prod = 1
            for a in t:
                if a:
                    prod *= a
            if prod == v and any(t):
                allowed.append(t)
        m.AddAllowedAssignments([cnt[d][0] for d in "UDLR"], allowed)

    # Candidate mirror lines and rotation centers (in doubled coordinates)
    syms = []

    def add_sym(fn, name):
        b = m.NewBoolVar(name)
        syms.append((b, name))
        for r, c in CELLS:
            q = fn(r, c)
            if q is None or not inb(*q):
                m.Add(s[(r, c)] == 0).OnlyEnforceIf(b)
            else:
                m.Add(s[(r, c)] == s[q]).OnlyEnforceIf(b)

    for a in range(0, 2 * N - 1):
        add_sym(lambda r, c, a=a: (r, a - c), f"vert x={a/2}")
        add_sym(lambda r, c, a=a: (a - r, c), f"horiz y={a/2}")
    for k in range(-(N - 1), N):
        add_sym(lambda r, c, k=k: (c - k, r + k), f"diag c-r={k}")
    for k in range(0, 2 * N - 1):
        add_sym(lambda r, c, k=k: (k - c, k - r), f"anti r+c={k}")
    for a in range(0, 2 * N - 1):
        for b2 in range(0, 2 * N - 1):
            add_sym(lambda r, c, a=a, b2=b2: (a - r, b2 - c), f"rot180 ({a/2},{b2/2})")
            if (a + b2) % 2 == 0:
                def f90(r, c, a=a, b2=b2):
                    rr = a + 2 * c - b2
                    cc = b2 - 2 * r + a
                    if rr % 2 or cc % 2:
                        return None
                    return (rr // 2, cc // 2)
                add_sym(f90, f"rot90 ({a/2},{b2/2})")
    m.AddBoolOr([b for b, _ in syms])

    sol = cp_model.CpSolver()
    sol.parameters.num_workers = 8
    found = []
    while len(found) < 50:
        if sol.Solve(m) not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        sh = [p for p in CELLS if sol.Value(s[p])]
        cs = comps(sh)
        if len(cs) > 1:
            for comp in cs:
                m.Add(sum(s[y] for y in nbrs(comp)) >= 1 - len(comp) + sum(s[x] for x in comp))
            continue
        found.append(sh)
        print(f"Solution #{len(found)} ({len(sh)} shaded cells), symmetries: {[n for b, n in syms if sol.Value(b)]}")
        sh_set = set(sh)
        for r in range(N):
            print("".join("#" if (r, c) in sh_set else "." for c in range(N)))
        m.AddBoolOr([s[p].Not() for p in sh] + [s[p] for p in CELLS if p not in sh_set])
    print("Total solutions:", len(found))


if __name__ == "__main__":
    main()
